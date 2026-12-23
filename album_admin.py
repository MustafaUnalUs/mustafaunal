"""Apply explicitly committed owner management requests to published album metadata.

No source assets are deleted/rewritten. Requests are an auditable, reversible
overlay applied during the existing authenticated repository build.
"""
from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path
import copy

SCHEMA = 1
DATA = re.compile(r'(<script type="application/json" id="data">)(.*?)(</script>)', re.S)
KEY = re.compile(r"^[a-zA-Z0-9_-]{1,100}$")
REQ = re.compile(r"^\d{8}T\d{9}Z-[0-9a-f]{8}\.json$")


def packed(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def fingerprint(album):
    # The JS panel hashes the same two-element JSON value.
    return hashlib.sha256(packed([album["name"], [str(p["id"]) for p in album["_photos"]]]).encode()).hexdigest()


def valid_name(value):
    if not isinstance(value, str) or not 1 <= len(value.strip()) <= 180 or any(ord(x) < 32 for x in value):
        raise ValueError("Geçersiz albüm adı")
    return value.strip()


def read_album(a, out):
    if "_photos" not in a:
        if "photos" in a:
            a["_photos"] = copy.deepcopy(a["photos"])
        else:
            photos = []
            for name in a["files"]:
                if not isinstance(name, str) or not name.startswith("/objektifimden/veri/") or not name.endswith(".json") or ".." in name or "?" in name:
                    raise ValueError("Geçersiz albüm veri yolu")
                rows = json.loads((out / name.lstrip("/")).read_text(encoding="utf-8"))
                if not isinstance(rows, list):
                    raise ValueError("Geçersiz fotoğraf verisi")
                photos.extend(rows)
            a["_photos"] = photos
        if len(a["_photos"]) != a["count"] or any(not isinstance(p,dict) or not p.get("id") or not p.get("src") for p in a["_photos"]):
            raise ValueError("Albüm kaynak verisi değişmiş")
    return a


def selection(spec, length):
    if not isinstance(spec, str) or not re.fullmatch(r"(?:\d+(?:-\d+)?)(?:,\d+(?:-\d+)?)*", spec):
        raise ValueError("Geçersiz seçim")
    indices = set()
    for s in spec.split(","):
        endpoints = [int(n) for n in s.split("-")]
        start, end = endpoints[0], endpoints[-1]
        if not 0 <= start <= end < length:
            raise ValueError("Seçim albüm dışında")
        indices.update(range(start, end + 1))
    return indices


def apply_request(albums, operations, out):
    """All-or-nothing; optimistic validation avoids stale selection."""
    if not isinstance(operations,list) or not 1 <= len(operations) <= 2000:
        raise ValueError("Geçersiz işlem listesi")
    state = copy.deepcopy(albums)
    def get(key, expected):
        if not isinstance(key,str) or key not in state:
            raise ValueError("Albüm bulunamadı")
        a = read_album(state[key],out)
        if not isinstance(expected,str) or fingerprint(a) != expected:
            raise ValueError("Albüm güncellenmiş; paneli yenileyip tekrar deneyin: "+a["name"])
        return a
    def update(a, rows):
        a["_photos"] = rows
        a["count"] = len(rows)
        a["_changed"] = True
        if rows and not any(str(p["id"])==str(a.get("cover","")) for p in rows):
            a["cover"] = str(rows[0]["id"])
            a["hero"] = rows[0]["src"]
            a["alt"] = a["name"]
        elif not rows:
            a["cover"],a["hero"],a["alt"] = "", "", a["name"]
    for op in operations:
        if not isinstance(op,dict):
            raise ValueError("Geçersiz işlem")
        typ=op.get("op")
        key=op.get("album")
        if typ=="create":
            if not isinstance(key,str) or not KEY.fullmatch(key) or not key.startswith("admin-") or key in state:
                raise ValueError("Geçersiz yeni albüm kodu")
            name=valid_name(op.get("name"))
            state[key]={"key":key,"name":name,"place":"Objektifimden","cover":"","hero":"","alt":name,"intro":"","count":0,"_photos":[],"_changed":True}
            continue
        a=get(key,op.get("hash"))
        if typ=="rename":
            a["name"]=valid_name(op.get("name"))
            a["alt"]=a["name"]
            a["_changed"]=True
            continue
        if typ=="deleteAlbum":
            del state[key]
            continue
        if typ not in {"remove","move","copy","merge"}:
            raise ValueError("Bilinmeyen işlem")
        indices = set(range(a["count"])) if typ=="merge" else selection(op.get("rows"),a["count"])
        if typ in {"move","copy","merge"}:
            dest=op.get("target")
            if key==dest:
                raise ValueError("Hedef aynı albüm")
            b=get(dest,op.get("targetHash"))
            ids={str(p["id"]) for p in b["_photos"]}
            combined=list(b["_photos"])
            for i in sorted(indices):
                p=a["_photos"][i]
                pid=str(p["id"])
                if pid not in ids:
                    combined.append(p)
                    ids.add(pid)
            update(b,combined)
        if typ=="merge":
            del state[key]
        elif typ in {"remove","move"}:
            update(a,[p for i,p in enumerate(a["_photos"]) if i not in indices])
    return state


def write_overlay(out, requests):
    out = Path(out)
    page=out/"objektifimden/index.html"
    raw=page.read_text(encoding="utf-8")
    m=DATA.search(raw)
    if not m:
        raise ValueError("Albüm listesi bulunamadı")
    original=json.loads(m.group(2))
    if not isinstance(original,list) or len({a["key"] for a in original})!=len(original):
        raise ValueError("Albüm listesi hatalı")
    albums={a["key"]:a for a in original}
    results=[]
    applied=[]
    for f in sorted(Path(requests).glob("*.json")):
        if not REQ.fullmatch(f.name):
            continue
        try:
            if f.stat().st_size>1_000_000:
                raise ValueError("İstek çok büyük")
            req=json.loads(f.read_text(encoding="utf-8"))
            if req.get("schema")!=SCHEMA or req.get("site")!="mustafaunal":
                raise ValueError("İstek için yanlış site veya sürüm")
            albums=apply_request(albums,req["operations"],out)
            results.append({"request":f.name,"status":"applied","count":len(req["operations"])})
            applied.append(f.name)
        except (ValueError,KeyError,TypeError,FileNotFoundError) as exc:
            results.append({"request":f.name,"status":"rejected","reason":str(exc)[:240]})
    changed=bool(applied)
    if changed:
        data_dir=out/"objektifimden/veri"
        data_dir.mkdir(exist_ok=True)
        manifest=[]
        for a0 in albums.values():
            a={k:v for k,v in a0.items() if not k.startswith("_")}
            if a0.get("_changed"):
                a.pop("photos",None)
                files=[]
                rows=a0["_photos"]
                for n,i in enumerate(range(0,len(rows),400),1):
                    # Content-addressed version avoids stale CDN chunks.
                    block=packed(rows[i:i+400])
                    sha=hashlib.sha256(block.encode()).hexdigest()[:12]
                    name=f"admin-{a['key']}-{n:02d}-{sha}.json"
                    (data_dir/name).write_text(block,encoding="utf-8")
                    files.append("/objektifimden/veri/"+name)
                a["files"]=files
                if not a.get("hero"):
                    a["hero"]="/album-yonetimi/bos-album.svg"
            manifest.append(a)
        # Drop obsolete *generated* chunk lists; source JSON and image files stay intact.
        old_paths={u for a in original for u in a.get("files",[])}
        keep_paths={u for a in manifest for u in a.get("files",[])}
        for name in old_paths-keep_paths:
            if isinstance(name,str) and name.startswith("/objektifimden/veri/") and ".." not in name and name.endswith(".json"):
                (out/name.lstrip("/")).unlink(missing_ok=True)
        page.write_text(raw[:m.start(2)]+packed(manifest).replace("<","\\u003c")+raw[m.end(2):],encoding="utf-8")
    else:
        manifest=original
    admin=out/"album-yonetimi"
    admin.mkdir(exist_ok=True)
    slim=[{k:a[k] for k in ("key","name","place","count","files") if k in a} for a in manifest]
    (admin/"manifest.json").write_text(packed({"schema":SCHEMA,"site":"mustafaunal","albums":slim,"requests":results}),encoding="utf-8")
    print(f"Albüm yönetimi: {len(applied)} başarılı istek; {len(results)-len(applied)} reddedildi; {len(manifest)} albüm")
