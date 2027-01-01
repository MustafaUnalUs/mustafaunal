"""Kitap sayfaları ve okuma sayfaları (Mustafa Ünal sitesi, müze tasarımı).

Veriler data/kitap/ altında: düzenlenmiş PDF'lerden çıkarılmış bölümler (kitaplar/*.json) ve tanıtımlar.
"""
import html
import json
import math
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
K = ROOT / "data" / "kitap"
MEDIA_BASE = os.environ.get("MEDIA_BASE", "https://acipayam.com/")
MEDIA_RE = re.compile(r"https://acipayam\.com/([^\"\s<>]*?(?:\.mp3|/bolumler/))")
E = lambda s: html.escape(str(s or ""), quote=True)  # noqa: E731


def J(name):
    return json.loads((K / name).read_text(encoding="utf-8"))


def plain(s):
    return re.sub(r"<[^>]+>", "", html.unescape(s or ""))


def slugify(s):
    tr = str.maketrans("çğıöşüâîûÇĞİÖŞÜÂÎÛ", "cgiosuaiuCGIOSUAIU")
    return re.sub(r"[^a-z0-9]+", "-", plain(s).translate(tr).lower()).strip("-")[:60]


def minutes(words):
    return max(1, math.ceil(words / 200))


def tr_title(s):
    s = plain(s)
    if s in ("OPPSS! REPAIR", "NUH_BACKUP.ZIP"):
        return s
    if s.upper() != s:
        return s
    small = {"VE", "İLE", "DE", "DA", "Mİ", "MI", "MU", "MÜ", "Kİ", "YA"}
    keep = {"GAMEKS", "US", "PTT", "TRT", "ADB", "AI", "ADEBİR", "ACİBİR"}
    out = []
    for i, w in enumerate(s.split(" ")):
        low = w.replace("I", "ı").replace("İ", "i").lower()
        if i and w in small:
            out.append(low)
        elif re.sub(r"[’'].*$", "", w) in keep:
            out.append(w)
        else:
            out.append(low[:1].replace("i", "İ").upper() + low[1:] if low else low)
    return " ".join(out)


def mb(n):
    return f"{n / 1_048_576:.0f} MB" if n > 1_048_576 else f"{n / 1024:.0f} KB"


HOME, PAGES, USLU, SABIT = J("home.json"), J("book-pages.json"), J("uslu-dusler.json"), J("sabit.json")
SOON_SRC = next(u for u in HOME["upcoming"] if u["title"].startswith("Adı Konmamış"))

BOOKS = [
    {"slug": "icimde-kalan-cocuk", "title": "İçimde Kalan Çocuk", "author": "Mustafa Ünal", "seri": "Kitap I",
     "intro": PAGES["icimde-kalan-cocuk"]["intro"], "audio": PAGES["icimde-kalan-cocuk"]["audio_full"],
     "tracks": PAGES["icimde-kalan-cocuk"].get("tracks"), "tracks_base": PAGES["icimde-kalan-cocuk"]["chapters_audio_base"]},
    {"slug": "karanlik-odada-yedi-ay", "title": "Karanlık Odada Yedi Ay", "author": "Mustafa Ünal", "seri": "Kitap II",
     "intro": PAGES["karanlik-odada-yedi-ay"]["intro"], "audio": PAGES["karanlik-odada-yedi-ay"]["audio_full"]},
    {"slug": "uslu-dusler", "title": "US’lu Düşler", "subtitle": "Olmuş Zekâ", "author": "Mustafa Ünal", "seri": "Kitap III · Bonus",
     "intro": USLU["intro"], "overview": USLU["overview"], "audio": USLU["audio_full"], "audio_len": USLU["listen"]["duration"]},
    {"slug": "adi-konmamis-islere-don-bicen-adam", "title": "Adı Konmamış İşlere Don Biçen Adam", "author": "Mustafa Ünal",
     "seri": "Kitap IV · Hazırlanıyor", "soon": True, "status": SOON_SRC["status"],
     "intro": SOON_SRC["tagline"] + " " + " ".join(SOON_SRC["paragraphs"])},
    {"slug": "gonul-dostu", "title": "Gönül Dostu", "subtitle": "Sabit Kızılhan ile Yol Yürümek", "author": "Mustafa Ünal",
     "seri": "Kitap V · Hazırlanıyor", "soon": True, "status": "2027’de yayımlanması planlanıyor", "intro": next(u for u in HOME["upcoming"] if u["title"].startswith("Gönül"))["paragraphs"][0]},
    {"slug": "uslu-dimag", "title": "US’lu Dimağ", "author": "Mustafa Ünal", "seri": "Kitap VI · Final · Hazırlanıyor",
     "soon": True, "status": "2027’de yayımlanması planlanıyor",
     "intro": "Bu kitap öğretmek ya da ikna etmek için yazılmadı. Bir insanın hayatın içinde düşe kalka, zamanla oluşmuş us izlerinin kaydı; davranıştan zamana, güvenden vedaya doksan kısa öğreti."},
    {"slug": "bana-koyunu-anlat", "title": "Bana Köyünü Anlat", "author": "Sabit Kızılhan", "editor": "Mustafa Ünal",
     "role": "Sözlü tarih · Editörlük", "intro": SABIT["lead"], "audio": SABIT["audio_full"]},
    {"slug": "kelekcide-yasamak", "title": "Kelekçi’de Yaşamak", "author": "Dr. Oktar Öner", "editor": "Mustafa Ünal",
     "role": "Yayına hazırlık", "intro": PAGES["kelekcide-yasamak"]["intro"], "audio": PAGES["kelekcide-yasamak"]["audio_full"],
     "quote": PAGES["kelekcide-yasamak"]["quote"]},
    {"slug": "hatirla-ey-denizli", "title": "Hatırla Ey Denizli", "subtitle": "Denizli üzerine araştırma dosyaları", "author": "Mustafa Ünal",
     "by": "Yayına hazırlayan: Mustafa Ünal", "role": "Eski Denizli · Araştırma kitabı", "external_release": True,
     "intro": "Denizli’nin değişen sokakları, kaybolan yapıları, okulları, fabrikaları ve mahalleleri. Fotoğraflar, belgeler ve araştırmalar 29 bölüm, 713 sayfada bir araya getirildi. İlk dijital sürüm 24 Aralık 2026 tarihinde ücretsiz yayımlandı. Son güncelleme: 27 Aralık 2026 (17 × 24 cm; özgün görsel seçkisi, yeni araştırmalar, önsöz, sonsöz, teşekkür ve dört dizin). İlk basılı baskıya kadar canlı dijital kitap olarak güncellenmeye devam edecektir.",
     "ext": [("Çevrimiçi oku", "/api/kitap-hatirla?v=20261227-713"), ("Kitabın tamamında ara", "/kitaplar/hatirla-ey-denizli/ara/"), ("Web PDF indir (62 MB)", "/api/kitap-hatirla?download=web&v=20261227-713"), ("Tam kalite PDF indir (146 MB)", "/api/kitap-hatirla?download=full&v=20261227-713")]},
    {"slug": "denizlinin-insan-hafizasi", "title": "Denizli’nin İnsan Hafızası", "subtitle": "Yapay zekâ çağında son organik Denizlililer", "author": "Mustafa Ünal",
     "role": "Eski Denizli · Araştırma kitabı", "external_release": True, "soon": False, "status": "Yayında",
     "note": "Dijital yayın: 1 Ocak 2027. 393 kişi, 316 sayfa.", "intro": "Antik çağdan günümüze Denizli’ye iz bırakmış insanların yaşam öyküleri; arşiv fotoğrafları, belgeler, yazılı kaynaklar ve yerel tanıklıklarla. Hatırla Ey Denizli’nin tamamlayıcı eseri.", "sahsiyet_project": True},
    {"slug": "eski-denizli-ortak-hafiza", "title": "Eski Denizli", "subtitle": "Denizli’nin Ortak Hafızası", "author": "Mustafa Ünal",
     "by": "Derleyen: Mustafa Ünal", "role": "Eski Denizli · Fotoğraf albümü", "soon": True,
     "status": "Albüm hazırlanıyor", "note": "Ücretsiz dağıtılacak; satılmayacak.",
     "intro": "Eski Denizli arşivinden seçilmiş 237 fotoğraf ve belgeyle Denizli’nin albümü: meydanlar, çarşılar, okullar, Pamukkale, ilçeler, kaybolan yapılar ve devlet arşivinden belgeler.",
     "ext": [("Albüm hakkında", "https://eskidenizli.com/kitaplik/#kitabimiz"), ("eskidenizli.com", "https://eskidenizli.com/")]},
]
SERIES = [b for b in BOOKS if b.get("seri")]
for b in BOOKS:
    b["base"] = f"/kitaplar/{b['slug']}/"
    b["cover"] = f"/img/kapak/{b['slug']}.webp?v=6"
    if not b.get("soon") and not b.get("external_release"):
        b["data"] = J(f"kitaplar/{b['slug']}.json")
        b["pdf"] = f"/indir/{b['slug']}.pdf"
        b["pdf_size"] = (ROOT / "static" / "indir" / f"{b['slug']}.pdf").stat().st_size
        b["words"] = sum(c["words"] for c in b["data"]["chapters"])

INTERVIEWS = {int(i["no"]): i for i in SABIT["interviews"]}
for c in next(b for b in BOOKS if b["slug"] == "bana-koyunu-anlat")["data"]["chapters"]:
    m = re.match(r"(\d+)\.\s", c["title"])
    if m and int(m.group(1)) in INTERVIEWS:
        c["interview"] = INTERVIEWS[int(m.group(1))]


def chapter_url(book, i):
    return f"{book['base']}bolum/{i + 1:02d}/"


def yt(vid, title="Video"):
    return (f'<div class="yt" data-id="{E(vid)}"><button type="button" aria-label="{E(title)} videosunu oynat">'
            f'<img src="https://i.ytimg.com/vi/{E(vid)}/hqdefault.jpg" alt="" loading="lazy" width="480" height="360">'
            f'<span class="yt-play" aria-hidden="true"></span><span class="yt-title">{E(title)}</span></button></div>')


def fix_yt(htm):
    return re.sub(r'<div class="yt" data-id="([\w-]+)" data-title="([^"]*)"></div>',
                  lambda m: yt(m.group(1), html.unescape(m.group(2))), htm)


_IDS = {}


def uniq_id(base):
    """Aynı sayfada aynı başlık birden çok kez geçerse -2, -3 eki."""
    n = _IDS.get(base, 0) + 1
    _IDS[base] = n
    return base if n == 1 else f"{base}-{n}"


def render_blocks(blocks, slug):
    _IDS.clear()
    out, first = [], True
    for b in blocks:
        k, h = b["k"], b.get("h", "")
        t = plain(h).strip()
        if k == "img":
            cap = b.get("cap", "")
            out.append(f'<figure class="r-photo"><img src="{b["src"]}" alt="{E(plain(cap) or "Kitaptan fotoğraf")}" '
                       f'width="{b["w"]}" height="{b["ht"]}" loading="lazy">' + (f"<figcaption>{cap}</figcaption>" if cap else "") + "</figure>")
        elif k == "orn":
            out.append('<p class="orn" aria-hidden="true">◆</p>')
        elif k == "h3":
            out.append(f'<h2 class="sub" id="{uniq_id(slugify(t))}">{h}</h2>')
        elif k == "verse":
            out.append(f'<p class="verse">{h}</p>')
        elif k == "small":
            out.append(f'<p class="note">{h}</p>')
        else:
            c = ["alt"] if k == "alt" else []
            if t.startswith("✧"):
                c = ["bro"]
                h = re.sub(r"^\s*✧\s*", "", h)
            if first and k == "p" and not c and len(t) > 120:
                c.append("lead-p")
                first = False
            out.append(f'<p{" class=" + chr(34) + " ".join(c) + chr(34) if c else ""}>{h}</p>')
    return "\n".join(out)


def covers(b):
    if b.get("sahsiyet_project"):
        return '<figure class="bk-covers"><a href="https://eskidenizli.com/img/denizlinin-insan-hafizasi-on-20270102-393.webp"><img src="https://eskidenizli.com/img/denizlinin-insan-hafizasi-on-20270102-393.webp" alt="Ön kapak" width="1085" height="1531"><span>Ön kapak</span></a><a href="https://eskidenizli.com/img/denizlinin-insan-hafizasi-arka-20270102-393.webp"><img src="https://eskidenizli.com/img/denizlinin-insan-hafizasi-arka-20270102-393.webp" alt="Arka kapak" width="1085" height="1531"><span>Arka kapak</span></a><figcaption>Kapakları büyütmek için dokunun.</figcaption></figure>'
    if b.get("external_release"):
        front = "https://eskidenizli.com/img/hatirla-ey-denizli-on.webp?v=20261224"
        back = "https://eskidenizli.com/img/hatirla-ey-denizli-arka-20261227-713.png"
        return f'<figure class="bk-covers"><a href="{front}"><img src="{front}" alt="Ön kapak" width="1029" height="1600"><span>Ön kapak</span></a><a href="{back}"><img src="{back}" alt="Arka kapak" width="1253" height="1769"><span>Arka kapak</span></a><figcaption>Kapak fotoğrafı: Lise Caddesi, 1965–1966 · Türkay Arkadaş arşivi.</figcaption></figure>'
    items = ""
    for side, label in (("", "Ön kapak"), ("-arka", "Arka kapak")):
        items += (f'<button type="button" class="zoom" data-full="/img/kapak/{b["slug"]}{side}-buyuk.webp?v=6" '
                  f'data-back="/img/kapak/{b["slug"]}{"-arka" if not side else ""}-buyuk.webp?v=6" data-label="{E(b["title"])} · {label}" '
                  f'aria-label="{E(b["title"])}, {label.lower()}: büyüt"><img src="/img/kapak/{b["slug"]}{side}.webp?v=6" '
                  f'alt="{E(b["title"])} {label.lower()}" width="400" height="620"><span>{label}</span></button>')
    return f'<figure class="bk-covers">{items}<figcaption>Büyütmek ve okumak için kapağa dokunun</figcaption></figure>'


def series_strip(book):
    if not book.get("seri"):
        return ""
    li = "".join(
        f'<li><a href="{b["base"]}"{" aria-current=" + chr(34) + "page" + chr(34) if b is book else ""}>'
        f'<img src="{b["cover"]}" alt="" width="400" height="620" loading="lazy"><span class="s-no">{E(b["seri"])}</span>'
        f'<span class="s-t">{E(b["title"])}</span></a></li>' for b in SERIES)
    return (f'<section class="bk-series"><h2>US’lu Anlatılar</h2><p>Altı kitaplık seri. Her kitap tek başına da okunabilir. <a href="/uslu-anlatilar/">Okuma sırası ve seri hakkında</a></p>'
            f'<ol>{li}</ol></section>')


def toc(book):
    rows, part = [], object()
    for i, c in enumerate(book["data"]["chapters"]):
        if c["part"] != part:
            part = c["part"]
            if rows:
                rows.append("</ol>")
            rows.append((f'<h3 class="toc-part">{E(tr_title(part))}</h3>' if part else "") + '<ol class="toc">')
        title = c["interview"]["title"] + " · " + c["interview"]["subtitle"] if c.get("interview") else tr_title(c["title"])
        rows.append(f'<li><a href="{chapter_url(book, i)}"><span class="toc-n">{i + 1:02d}</span>'
                    f'<span class="toc-t">{E(title)}</span></a></li>')
    rows.append("</ol>")
    return "\n".join(rows)


SHARE_IC = {
    "wa": '<path d="M12 3a9 9 0 0 0-7.8 13.5L3 21l4.6-1.2A9 9 0 1 0 12 3z"/><path d="M9 8.5c0 3.5 3 6.5 6.5 6.5l1-1.6-2-1-1 1c-1.2-.5-2.4-1.7-2.9-2.9l1-1-1-2z"/>',
    "fb": '<path d="M14 8h3V4h-3a4 4 0 0 0-4 4v3H7v4h3v6h4v-6h3l1-4h-4V8z"/>',
    "x": '<path class="xl" d="M18.9 1.15h3.68l-8.04 9.19L24 22.85h-7.41l-5.8-7.58-6.64 7.58H.47l8.6-9.83L0 1.15h7.59l5.24 6.93zM17.6 20.64h2.04L6.49 3.24H4.3z"/>',
}
SHARE_FALLBACK = {"wa": "https://wa.me/", "fb": "https://www.facebook.com/", "x": "https://x.com/"}


def share_links():
    return "".join(
        f'<a class="sh sh-{k}" data-share="{k}" href="{SHARE_FALLBACK[k]}" target="_blank" rel="noopener" aria-label="{n} ile paylaş" title="{n}">'
        f'<svg viewBox="0 0 24 24" aria-hidden="true">{SHARE_IC[k]}</svg><span>{n}</span></a>'
        for k, n in (("wa", "WhatsApp"), ("fb", "Facebook"), ("x", "X")))


def share_mini():
    return f'<div class="share-mini"><span>Paylaş:</span>{share_links()}</div>'


def share_bar():
    return (f'<aside class="share" aria-label="Paylaş"><div class="share-in"><p>Bu bölümü paylaşın</p>'
            f'<div class="share-row">{share_links()}</div></div></aside>')


def build_pdf(b, layout):
    """Kitabın PDF'ini site içinde sayfa sayfa gösterir."""
    body = (f'<div class="po" id="pdfoku" data-pdf="{b["pdf"]}">'
            f'<div class="po-bar"><a href="{b["base"]}">← Kitap</a><span class="po-title">{E(b["title"])}</span>'
            f'<span class="po-info">Yükleniyor…</span>'
            f'<button type="button" data-zoom="-0.2" aria-label="Küçült">A−</button><button type="button" data-zoom="0.2" aria-label="Büyüt">A+</button>'
            f'<button type="button" data-start>Başa dön</button><a href="{b["pdf"]}" download>İndir</a></div>'
            f'<div class="po-pages"></div></div>'
            f'<script src="/assets/pdfjs/pdf.min.js"></script><script src="/assets/pdfoku.js?v=2"></script>')
    return layout(b["base"] + "pdf/", f"{b['title']} · PDF · Mustafa Ünal", body, desc=f"{b['title']} — PDF olarak oku", cls="page-pdf")


def build_book(b, layout):
    by = E(b["by"]) if b.get("by") else E(b["author"]) + (f" · Editör: {E(b['editor'])}" if b.get("editor") else "")
    kicker = f"US’lu Anlatılar · {b['seri']}" if b.get("seri") else b.get("role", "")
    sub = f'<p class="bk-sub">{E(b["subtitle"])}</p>' if b.get("subtitle") else ""
    if b.get("sahsiyet_project"):
        facts = '<p class="bk-status" style="color:#237a42"><b>YAYINDA</b> · 393 kişi · 316 sayfa · Ücretsiz · 1 Ocak 2027</p>'
        actions = '<div class="bk-actions ba-n2"><a class="ba ba-main" href="/api/kitap-insan-hafizasi?v=20270102-393"><span>Çevrimiçi oku</span></a><a class="ba" href="/api/kitap-insan-hafizasi?download=web&amp;v=20270102-393"><span>Web PDF indir</span></a><a class="ba" href="/api/kitap-insan-hafizasi?download=full&amp;v=20270102-393"><span>Tam kalite PDF indir</span></a></div>'
        body_main = '<section class="bk-panel" style="max-width:48rem;margin:2rem auto"><h2>Canlı dijital kitap</h2><p>İlk basılı baskıya kadar doğrulanmış yeni isimlerle güncellenmeye devam edecektir. İlk dijital sürüm 1 Ocak 2027 tarihinde 368 kişi ve 333 sayfa olarak yayımlandı. Güncel sürüm: 393 kişi, 316 sayfa.</p></section>'
    elif b.get("external_release"):
        facts = '<p class="bk-status" style="color:#237a42"><b>YAYINDA</b> · 29 bölüm · 713 sayfa · 17 × 24 cm · Ücretsiz</p>'
        actions = '<div class="bk-actions ba-n2">' + "".join(
            f'<a class="ba{" ba-main" if i == 0 else ""}" href="{E(u)}" rel="noopener"><span>{E(label)}</span></a>' for i,(label,u) in enumerate(b["ext"])) + '</div>'
        body_main = '<section class="bk-panel" style="max-width:48rem;margin:2rem auto"><h2>Kitabın 30 saniyelik tanıtımı</h2><video controls playsinline preload="metadata" width="1280" height="720" style="max-width:100%;height:auto" poster="https://eskidenizli.com/img/hatirla-ey-denizli-3b.webp?v=20261224" src="https://eskidenizli.com/filmler/hatirla-ey-denizli-tanitim.mp4"></video><p><a href="https://eskidenizli.com/arastirma/">Eski Denizli araştırma dosyaları</a></p></section><section class="bk-panel" style="max-width:48rem;margin:2rem auto"><h2>Canlı dijital kitap · Sürüm geçmişi</h2><p>İlk basılı baskıya kadar yeni belgeler, fotoğraflar ve bilgilerle güncellenecektir. İçerik ve mizanpaj değiştikçe sayfa sayısı artabilir veya azalabilir.</p><ul><li>24.12.2026 · 721 sayfa · İlk dijital yayın</li><li>25.12.2026 · 725 sayfa · Sağlık Yurdu araştırması ve dizinler</li><li>26.12.2026 · 527 sayfa · Yeni mizanpaj ve dizinler</li><li>27.12.2026 · 677 sayfa · Esnaf, kebap, türbe, özgün görsel seçkisi, önsöz, sonsöz, teşekkür ve dört dizin</li><li>27.12.2026 · 688 sayfa · Türbe araştırması, Eskiköy Müderris Süleyman Efendi, teşekkür ve dizinler</li><li><b>27.12.2026 · 713 sayfa</b> · Tarihî pazarlar, kronoloji ve dört dizin</li></ul></section>'
    elif b.get("soon"):
        facts = ""
        actions = f'<p class="bk-status"><b>Henüz yayında değil.</b> {E(b["status"])}. {E(b.get("note") or "Yayımlandığında burada okunabilecek, PDF olarak indirilebilecek.")}</p>'
        if b.get("ext"):
            actions += (f'<div class="bk-actions ba-n{len(b["ext"]) - 1}">' + "".join(
                f'<a class="ba{" ba-main" if i == 0 else ""}" href="{E(u)}" rel="noopener"><span>{E(t)}</span></a>' for i, (t, u) in enumerate(b["ext"])) + "</div>")
        body_main = ""
    else:
        facts = ""
        ic = lambda d: f'<svg viewBox="0 0 24 24" aria-hidden="true">{d}</svg>'
        I_READ = '<path d="M3 5.5c3-1.2 6-1.2 9 .8 3-2 6-2 9-.8V19c-3-1.2-6-1.2-9 .8-3-2-6-2-9-.8z"/><path d="M12 6.3v13.5"/>'
        I_PDF = '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>'
        I_DL = '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>'
        I_AU = '<path d="M4 14v-2a8 8 0 0 1 16 0v2"/><rect x="3" y="14" width="4" height="6" rx="1.5"/><rect x="17" y="14" width="4" height="6" rx="1.5"/>'
        acts = [f'<a class="ba ba-main" href="{chapter_url(b, 0)}">{ic(I_READ)}<span>Okumaya başla</span></a>',
                f'<a class="ba" href="{b["base"]}pdf/">{ic(I_PDF)}<span>PDF oku</span></a>',
                f'<a class="ba" href="{b["pdf"]}" download>{ic(I_DL)}<span>İndir <small>{mb(b["pdf_size"])}</small></span></a>']
        if b.get("audio"):
            acts.append(f'<a class="ba" href="#dinle">{ic(I_AU)}<span>Dinle</span></a>')
        actions = f'<div class="bk-actions ba-n{len(acts) - 1}">' + "".join(acts) + "</div>"
        side = []
        if b.get("overview"):
            side.append('<section class="bk-panel"><h2>Kitabın içinden</h2>' + "".join(f"<p>{E(p)}</p>" for p in b["overview"]) + "</section>")
        if b.get("quote"):
            side.append(f'<blockquote class="bk-quote">{E(b["quote"])}</blockquote>')
        if b.get("audio"):
            tracks = ""
            if b.get("tracks"):
                tracks = '<h3 class="toc-part">Bölüm bölüm dinle</h3><ol class="toc">' + "".join(
                    f'<li><a href="{E(b["tracks_base"] + t["file"])}"><span class="toc-n">{t["track"]:02d}</span>'
                    f'<span class="toc-t">{E(tr_title(t["title"]))}</span><span class="toc-m">{int(t["planned_duration_seconds"]) // 60}:'
                    f'{int(t["planned_duration_seconds"]) % 60:02d}</span></a></li>' for t in b["tracks"]) + "</ol>"
            side.append(f'<section class="bk-panel" id="dinle"><h2>Sesli kitap</h2>'
                        f'<p class="muted">{"Bu ses kaydı önceki sürüme aittir (48:01). PDF ve çevrimiçi okuma metni 25 Aralık 2026 tarihinde güncellendi. Yeni ses kaydı hazırlanacak." if b["slug"] == "uslu-dusler" else "Kayıt kitabın ilk yayımlanan sürümünden hazırlandı; metindeki son düzeltmeler kayda yansımamış olabilir."}</p>'
                        f'<audio controls preload="none" src="{E(b["audio"])}"></audio>{tracks}</section>')
        body_main = (f'<div class="bk-body"><section class="bk-toc" id="icindekiler"><h2>İçindekiler</h2>{toc(b)}</section>'
                     f'<aside class="bk-side">{"".join(side)}</aside></div>')
    body = f"""<section class="bk-hero">
  {covers(b)}
  <div class="bk-copy">
    <p class="salon-no">{E(kicker)}</p>
    <h1>{E(b['title'])}</h1>{sub}
    <p class="bk-by">{by}</p>
    <p class="bk-intro">{E(b['intro'])}</p>
    {facts}{actions}
    {share_mini()}
  </div>
</section>
{series_strip(b)}
{body_main}
<p class="bk-back"><a href="/#kitaplar">Bütün kitaplar</a></p>"""
    return layout(b["base"], f"{b['title']} · Mustafa Ünal", body, desc=b["intro"][:160], cls="page-book")



def _tn(s):
    s = s.replace("İ", "i").replace("I", "ı").lower().translate(str.maketrans("ışğüöçâî", "isguocai"))
    return re.sub(r"[^a-z0-9]", "", s)


def chapter_track(book, title):
    """Bölümün kendi ses kaydı (başlık eşleştirmesiyle)."""
    tr = book.get("tracks") or []
    k = _tn(title)
    t = next((t for t in tr if _tn(t["title"]) == k), None) or \
        next((t for t in tr if _tn(t["title"])[:12] == k[:12]), None)
    return (book["tracks_base"] + t["file"], int(t["planned_duration_seconds"])) if t else None


def _segments():
    p = ROOT / "data/kitap/bolum-sesleri.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


SEGMENTS = _segments()


def listen_box(book, title):
    t = chapter_track(book, title)
    extra = ""
    if not t:
        seg = SEGMENTS.get(book["slug"], {}).get(title)
        if not seg or not book.get("audio"):
            return ""
        a, z = seg
        t = (f'{book["audio"]}#t={a},{z}', int(z - a))
        extra = f' data-start="{a}" data-end="{z}"'
    src, sec = t
    return (f'<figure class="dinle-kutu"><figcaption><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 14v-2a8 8 0 0 1 16 0v2"/>'
            f'<rect x="3" y="14" width="4" height="6" rx="1.5"/><rect x="17" y="14" width="4" height="6" rx="1.5"/></svg>'
            f'<span>{"Önceki sürümün ses kaydı" if book["slug"] == "uslu-dusler" else "Bu bölümü dinleyin"}</span><small>{sec // 60}:{sec % 60:02d} · {"önceki sürüm" if book["slug"] == "uslu-dusler" else "sesli kitap"}</small></figcaption>'
            f'<audio controls preload="none" src="{html.escape(src)}"{extra}></audio></figure>')

def build_chapter(b, i, layout):
    ch = b["data"]["chapters"]
    c = ch[i]
    iv = c.get("interview")
    title = iv["title"] if iv else tr_title(c["title"])
    lead = f'<p class="r-lead">{E(iv["subtitle"])}</p>' if iv else ""
    video = yt(iv["video"], f'{iv["title"]} — {iv["subtitle"]}') if iv and iv.get("video") else ""
    extra = ('<section class="r-extra">' + "".join(fix_yt(x) for x in iv["extra"]) + "</section>") if iv and iv.get("extra") else ""
    part = f'<p class="r-part">{E(tr_title(c["part"]))}</p>' if c.get("part") else ""
    prev_ = (chapter_url(b, i - 1), tr_title(ch[i - 1]["title"])) if i else None
    next_ = (chapter_url(b, i + 1), tr_title(ch[i + 1]["title"])) if i + 1 < len(ch) else None
    pager = ('<nav class="r-pager" aria-label="Bölümler">'
             + (f'<a href="{prev_[0]}"><small>Önceki bölüm</small>{E(prev_[1])}</a>' if prev_ else "<span></span>")
             + (f'<a class="nx" href="{next_[0]}"><small>Sonraki bölüm</small>{E(next_[1])}</a>' if next_ else
                f'<a class="nx" href="{b["base"]}"><small>Kitabın sonu</small>Kitabın sayfasına dön</a>') + "</nav>")
    body = f"""<div class="progress" aria-hidden="true"><span></span></div>
<nav class="r-band" aria-label="Kitap"><a href="{b['base']}"><img src="{b['cover']}" alt="" width="40" height="62">{E(b['title'])}</a><span>Bölüm {i + 1} / {len(ch)}</span></nav>
<article data-kaynak="mustafaunal.tr" class="reader">
  <header class="r-head">
    <p class="r-num" aria-hidden="true">{i + 1:02d}</p>{part}
    <h1>{E(title)}</h1>{lead}
    <div class="r-tools" role="group" aria-label="Okuma ayarları"><span>Yazı boyutu</span>
      <button type="button" data-size="-1" aria-label="Yazıyı küçült">A−</button><button type="button" data-size="1" aria-label="Yazıyı büyüt">A+</button>
      <a href="{b['base']}#icindekiler">İçindekiler</a></div>
    {share_mini()}
    {listen_box(b, c['title'])}
  </header>
  {video}
  <div class="r-text">
{render_blocks(c["blocks"], b["slug"])}
  </div>
  {extra}
  {pager}
</article>"""
    return layout(chapter_url(b, i), f"{title} · {b['title']}", body, desc=f"{b['title']} — {title}", cls="page-reader")


def build_all(write_raw, layout):
    def write(path, content):
        write_raw(path, MEDIA_RE.sub(lambda m: MEDIA_BASE + m.group(1), content))
    n = 0
    for b in BOOKS:
        write(b["base"], build_book(b, layout))
        n += 1
        if b.get("soon") or b.get("external_release"):
            continue
        write(b["base"] + "pdf/", build_pdf(b, layout))
        n += 1
        for i in range(len(b["data"]["chapters"])):
            write(chapter_url(b, i), build_chapter(b, i, layout))
            n += 1
    # eski mustafaunal.tr adresleri
    redirects = {"/kitaplar/denizlinin-iz-birakan-sahsiyetleri/": "/kitaplar/denizlinin-insan-hafizasi/",
                 "/karanlik-odada-yedi-ay/": "/kitaplar/karanlik-odada-yedi-ay/",
                 "/kitaplar/uslu-dusler/dinle/": "/kitaplar/uslu-dusler/#dinle",
                 "/kitaplar/uslu-dusler/giris/": "/kitaplar/uslu-dusler/bolum/01/"}
    for src, dst in redirects.items():
        write(src, f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url={dst}">'
                   f'<link rel="canonical" href="{dst}"><title>Yönlendiriliyor</title><a href="{dst}">Devam etmek için tıklayın</a>')
    return n
