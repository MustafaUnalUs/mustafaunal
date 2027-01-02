#!/usr/bin/env python3
"""Mustafa Ünal kişisel sitesi (test sürümü) üreticisi.

data/ ve static/ klasörlerinden docs/ altına statik site üretir:  python3 build.py
"""
import html
import json
import os
import re
import shutil

import books
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "docs"
D = json.loads((ROOT / "data" / "site.json").read_text(encoding="utf-8"))
ORIGIN = "https://mustafaunal.tr"
# SITE_MODE=canli: mustafaunal.tr için (arama motorlarına açık, test notu yok). Varsayılan: test.
CANLI = os.environ.get("SITE_MODE", "test") == "canli"
READER = "https://acipayam.com"
ASSET_V = "67"
E = lambda s: html.escape(str(s or ""), quote=True)  # noqa: E731

SERIES = [
    {"slug": "icimde-kalan-cocuk", "no": "I", "title": "İçimde Kalan Çocuk", "path": "/kitaplar/icimde-kalan-cocuk/",
     "line": "Çocukluğun saf pusulasından vicdana uzanan ilk on dört yıl."},
    {"slug": "karanlik-odada-yedi-ay", "no": "II", "title": "Karanlık Odada Yedi Ay", "path": "/kitaplar/karanlik-odada-yedi-ay/",
     "line": "1990’da Ankara-Akyurt’ta geçen yedi ay ve otuz beş yıl sonra yeniden açılan bir hayat."},
    {"slug": "uslu-dusler", "no": "III", "tag": "Bonus", "title": "US’lu Düşler", "path": "/kitaplar/uslu-dusler/",
     "line": "Kırk sayfa civarında; aç, oku, bitir. Zihni dürtmeyi sürdüren küçük bir beyin jimnastiği."},
    {"slug": "adi-konmamis-islere-don-bicen-adam", "no": "IV", "soon": True,
     "title": "Adı Konmamış İşlere Don Biçen Adam", "path": "/kitaplar/adi-konmamis-islere-don-bicen-adam/",
     "line": "GAMEKS, işler, fikirler ve internet: adı konmamış işlerle geçen bir çalışma hayatı."},
    {"slug": "gonul-dostu", "no": "V", "soon": True, "title": "Gönül Dostu", "path": "/kitaplar/gonul-dostu/",
     "line": "Sabit Kızılhan ile yol yürümek: dostluğun ve hak mücadelesinin tanıklığı."},
    {"slug": "uslu-dimag", "no": "VI", "tag": "Final", "soon": True, "title": "US’lu Dimağ", "path": "/kitaplar/uslu-dimag/",
     "line": "Doksan öğretide ölçüsü oturmuş bir zihin."},
]
OTHERS = [
    {"slug": "bana-koyunu-anlat", "title": "Bana Köyünü Anlat", "role": "Sözlü tarih", "who": [("Yazar", "Sabit Kızılhan"), ("Editör", "Mustafa Ünal")], "path": "/kitaplar/bana-koyunu-anlat/",
     "line": "Acıpayam köylerinin anlatıcılarıyla hazırlanan sözlü tarih çalışması."},
    {"slug": "kelekcide-yasamak", "title": "Kelekçi’de Yaşamak", "role": "Hatıra kitabı", "who": [("Yazar", "Dr. Oktar Öner"), ("Yayına hazırlayan", "Mustafa Ünal")],
     "path": "/kitaplar/kelekcide-yasamak/", "line": "El yazmaları, mektuplar ve radyo kayıtlarıyla bir Kelekçi hafızası."},]
EDEN = [
    {"slug": "hatirla-ey-denizli", "title": "Hatırla Ey Denizli", "role": "Araştırma kitabı", "soon": False, "cover_url": "https://eskidenizli.com/img/hatirla-ey-denizli-on.webp?v=20261224", "who": [("Yayına hazırlayan", "Mustafa Ünal")],
     "path": "/kitaplar/hatirla-ey-denizli/", "line": "29 bölüm, 713 sayfa. Eski Denizli’nin ortak hafızası ücretsiz dijital kitap."},
    {"slug": "denizlinin-insan-hafizasi", "title": "Denizli’nin İnsan Hafızası", "role": "Araştırma kitabı", "soon": False, "cover_url": "https://eskidenizli.com/img/denizlinin-insan-hafizasi-on-20270102-393.webp", "who": [("Yazar", "Mustafa Ünal")],
     "path": "/kitaplar/denizlinin-insan-hafizasi/", "line": "Yapay zekâ çağında son organik Denizlililer · Yayında · 393 kişi, 316 sayfa"},
    {"slug": "eski-denizli-ortak-hafiza", "title": "Eski Denizli: Denizli’nin Ortak Hafızası", "role": "Fotoğraf albümü", "soon": True, "who": [("Derleyen", "Mustafa Ünal")],
     "path": "/kitaplar/eski-denizli-ortak-hafiza/", "line": "Eski Denizli arşivinden 237 fotoğraf ve belgeyle Denizli’nin albümü."},
]

SALONS = [("kitaplar", "Kitaplar"), ("fotograflar", "Fotoğraflar"), ("mazi", "Mazi"), ("doga", "Doğa"),
          ("calismalar", "Çalışmalar"), ("basin", "Basın"), ("hakkimda", "Hakkımda")]
NAV = [(f"#{a}", t) for a, t in SALONS[:2]] + [("/yazilar/", "Yazılar"), ("/zaman-tunelim/", "Zaman Tünelim")] + [(f"#{a}", t) for a, t in SALONS[2:4]] + [("/gameks/", "GAMEKS"), ("#hakkimda", "Hakkımda")]


TEST_NOTE = ('<p class="foot-note">Bu adres, mustafaunal.tr içeriğiyle hazırlanmış yeni tasarımın test sürümüdür. '
             f'Asıl site: <a href="{ORIGIN}/">mustafaunal.tr</a></p>')


def og_slug(path):
    """Paylaşım kartı: /kitaplar/<kitap>/ altındaki sayfalar o kitabın kartı."""
    m = path.split("/")
    if len(m) > 2 and m[1] == "kitaplar" and (ROOT / "static/img/paylas" / f"{m[2]}.jpg").exists():
        return m[2]
    return ""


WA_URL = "https://wa.me/mustafaunal_tr"
WA_IC = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3a9 9 0 0 0-7.8 13.5L3 21l4.6-1.2A9 9 0 1 0 12 3z"/><path d="M9 8.5c0 3.5 3 6.5 6.5 6.5l1-1.6-2-1-1 1c-1.2-.5-2.4-1.7-2.9-2.9l1-1-1-2z"/></svg>'




DIJITAL_KITAP_2027 = '<style>\n.dijital-kitap-2027{box-sizing:border-box;max-width:1220px;width:calc(100% - 2rem);margin:clamp(.75rem,2vw,1.6rem) auto;display:grid;grid-template-columns:minmax(0,.85fr) minmax(0,1.4fr);gap:clamp(1rem,3vw,2.6rem);align-items:center;padding:clamp(1rem,2.5vw,2rem);background:#14252f;color:#f4ecd9;border:1px solid #405861;border-radius:14px;overflow:hidden;font-family:inherit}\n.dijital-kitap-2027 *{box-sizing:border-box}\n.dijital-kitap-2027 .dk-kicker{font-size:.72rem;letter-spacing:.13em;color:#e0c58c;margin:0 0 .7rem;font-weight:700}\n.dijital-kitap-2027 h2{font-size:clamp(1.6rem,3.4vw,2.65rem);line-height:1.05;letter-spacing:-.025em;color:#f4ecd9;margin:0 0 .6rem}\n.dijital-kitap-2027 p{margin:.58rem 0;color:#e5dfce;line-height:1.45}\n.dijital-kitap-2027 .dk-links{display:flex;gap:.5rem;flex-wrap:wrap;margin-top:.85rem}\n.dijital-kitap-2027 .dk-link{display:inline-block;border:1px solid #b89c66;color:#f4ecd9;border-radius:5px;padding:.55rem .75rem;text-decoration:none;font-size:.9rem}\n.dijital-kitap-2027 .dk-link:hover,.dijital-kitap-2027 .dk-link:focus-visible{background:#30444c}\n.dijital-kitap-2027 figure{margin:0;min-width:0}\n.dijital-kitap-2027 video{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:contain;background:#081419;border-radius:8px;max-width:100%}\n.dijital-kitap-2027 figcaption{font-size:.73rem;margin:.5rem 0 0;color:#c2c8bd}\n@media(max-width:700px){.dijital-kitap-2027{grid-template-columns:1fr;width:calc(100% - 1.1rem);gap:.9rem;padding:1rem}}\n</style>\n<section class="dijital-kitap-2027" aria-labelledby="dijital-kitap-baslik" id="neden-dijital-kitap">\n<div><p class="dk-kicker">MUSTAFA ÜNAL · KİTAPLIK</p>\n<h2 id="dijital-kitap-baslik">Neden dijital kitap?</h2>\n<p>Bilgi değişir, hafıza büyür; kitaplar da gelişir.</p>\n<p>Çevrimiçi okuyun, sesli sürümleri dinleyin. PDF ve baskı dosyalarıyla kitaplar dilediğimiz zaman kâğıda dönüşebilir.</p>\n<div class="dk-links"><a class="dk-link" href="/#kitaplar">Kitaplığa git →</a></div></div>\n<figure><video controls playsinline preload="none" width="1280" height="720" poster="/filmler/neden-dijital-kitap-20270102.webp" aria-label="Neden dijital kitap? 60 saniyelik sesli tanıtım"><source src="/filmler/neden-dijital-kitap-20270102-60s.mp4" type="video/mp4">Tarayıcınız videoyu oynatamıyor. <a href="/filmler/neden-dijital-kitap-20270102-60s.mp4">Filmi açın.</a></video><figcaption>60 saniyelik sesli tanıtım · 2 Ocak 2027</figcaption></figure>\n</section>'
HAFIZA_YILBASI_2027 = '<style>\n.hafiza-yilbasi-2027{box-sizing:border-box;max-width:1220px;width:calc(100% - 2rem);margin:clamp(.75rem,2vw,1.6rem) auto;display:grid;grid-template-columns:minmax(0,.85fr) minmax(0,1.4fr);gap:clamp(1rem,3vw,2.6rem);align-items:center;padding:clamp(1rem,2.5vw,2rem);background:#101e24;color:#e9e1ce;border:1px solid #3c5051;border-radius:14px;overflow:hidden;font-family:inherit}\n.hafiza-yilbasi-2027 *{box-sizing:border-box}\n.hafiza-yilbasi-2027 .hy-kicker{font-size:.72rem;letter-spacing:.13em;color:#a4d6c3;margin:0 0 .7rem;font-weight:700}\n.hafiza-yilbasi-2027 h2{font-size:clamp(1.6rem,3.4vw,2.65rem);line-height:1.05;letter-spacing:-.025em;color:#eee6d5;margin:0 0 .6rem}\n.hafiza-yilbasi-2027 p{margin:.58rem 0;color:#e5ddc8;line-height:1.45}\n.hafiza-yilbasi-2027 .hy-date{color:#b8e5d2;font-size:clamp(1.03rem,2vw,1.3rem);font-weight:700}\n.hafiza-yilbasi-2027 .hy-link{display:inline-block;border:1px solid #839b90;color:#e9e1ce;border-radius:5px;padding:.55rem .75rem;margin-top:.65rem;text-decoration:none;font-size:.9rem}\n.hafiza-yilbasi-2027 .hy-link:hover,.hafiza-yilbasi-2027 .hy-link:focus-visible{background:#28433e}\n.hafiza-yilbasi-2027 figure{margin:0;min-width:0}\n.hafiza-yilbasi-2027 video{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:contain;background:#081419;border-radius:8px;max-width:100%}\n.hafiza-yilbasi-2027 figcaption{font-size:.73rem;margin:.5rem 0 0;color:#aebdb7}\n@media(max-width:700px){.hafiza-yilbasi-2027{grid-template-columns:1fr;width:calc(100% - 1.1rem);gap:.9rem;padding:1rem}.hafiza-yilbasi-2027 .hy-date{margin:.4rem 0}.hafiza-yilbasi-2027 figure{order:2}}\n</style>\n<section class="hafiza-yilbasi-2027" aria-labelledby="hafiza-yilbasi-baslik" id="hafiza-yilbasi">\n<div><p class="hy-kicker">2027 · YENİ YIL / YENİ KİTAP</p>\n<h2 id="hafiza-yilbasi-baslik">Denizli’nin İnsan Hafızası</h2>\n<p>Yapay zekâ çağında son organik Denizlililer.</p>\n<p class="hy-date">Yayında · <time datetime="2027-01-01">1 Ocak 2027</time> · 393 kişi, 316 sayfa</p>\n<p>Mustafa Ünal · Canlı dijital kitap</p>\n<a class="hy-link" href="/kitaplar/denizlinin-insan-hafizasi/">Kitabı oku →</a></div>\n<figure><video controls playsinline preload="none" width="1920" height="1080" poster="/filmler/insan-hafizasi-yayinda-20270101-60s.webp" aria-label="Denizli’nin İnsan Hafızası yayında: 2027’ye özel 60 saniyelik sesli duyuru"><source src="/filmler/insan-hafizasi-yayinda-20270101-60s.mp4" type="video/mp4">Tarayıcınız videoyu oynatamıyor. <a href="/filmler/insan-hafizasi-yayinda-20270101-60s.mp4">Filmi açın.</a></video><figcaption>2027’ye özel yayın duyurusu · 60 saniye · 1 Ocak 2027</figcaption></figure>\n</section>'

def layout(path, title, body, desc="", cls=""):
    nav = "".join(f'<a href="{("/" + h) if h.startswith("#") and path != "/" else h}">{t}</a>' for h, t in NAV)
    contact = "".join(f'<a href="{E(c["href"])}">{E(c["label"])}</a>' for c in D["contact"])
    og_image = "https://eskidenizli.com/img/denizlinin-insan-hafizasi-on-20270102-393.webp" if path == "/kitaplar/denizlinin-insan-hafizasi/" else f"{ORIGIN}/img/paylas/{og_slug(path) or 'mustafaunal-v2'}.jpg"
    return f"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc or D['hero']['text'])}">
<meta property="og:title" content="{E(title)}">
<meta property="og:locale" content="tr_TR">
<meta property="og:type" content="{'book' if og_slug(path) else 'website'}">
<meta property="og:site_name" content="Mustafa Ünal">
<meta property="og:url" content="{ORIGIN}{path}">
<meta property="og:description" content="{E(desc or D['hero']['text'])}">
<meta property="og:image" content="{E(og_image)}">
{"" if path == "/kitaplar/denizlinin-insan-hafizasi/" else '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'}
<meta name="twitter:card" content="summary_large_image">
{"" if CANLI else chr(60) + "meta name=" + chr(34) + "robots" + chr(34) + " content=" + chr(34) + "noindex" + chr(34) + ">"}
<link rel="canonical" href="{ORIGIN}{path}">
<meta name="theme-color" content="#16231d">
<script>(function(){{var t;try{{t=localStorage.getItem("tema")}}catch(e){{}}document.documentElement.setAttribute("data-theme",t==="light"?"light":"dark")}})()</script>
<link rel="icon" href="/img/favicon.svg?v=5" type="image/svg+xml">
<link rel="manifest" href="/site.webmanifest">
<link rel="apple-touch-icon" href="/img/uygulama5-180.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=Instrument+Sans:wght@400..700&display=swap">
<link rel="stylesheet" href="/assets/site.css?v={ASSET_V}">
</head>
<body class="{cls}">
<div class="torch" aria-hidden="true"></div>
<a class="skip" href="#icerik">İçeriğe geç</a>
<header class="bar">
  <a class="name" href="/"><svg class="name-ikon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="11.2" fill="#16231d" stroke="#bcc57e" stroke-width="1.6"/><g stroke="#83904a" stroke-width=".9"><line x1="22.20" y1="12.00" x2="10.97" y2="18.52"/><line x1="17.10" y1="20.83" x2="5.84" y2="14.37"/><line x1="6.90" y1="20.83" x2="6.87" y2="7.85"/><line x1="1.80" y1="12.00" x2="13.03" y2="5.48"/><line x1="6.90" y1="3.17" x2="18.16" y2="9.63"/><line x1="17.10" y1="3.17" x2="17.13" y2="16.15"/></g><circle cx="12" cy="12" r="7" fill="#16231d" stroke="#bcc57e" stroke-width=".8"/><text x="12" y="14.6" text-anchor="middle" font-family="DM Serif Display, Georgia, serif" font-size="7.4" fill="#bcc57e">US</text></svg><span class="name-stack"><span class="name-title">Mustafa Ünal</span></span></a>
  <a class="tema ara-btn" href="/ara/" aria-label="Sitede ara" title="Sitede ara"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg></a>
  <button type="button" class="tema" id="tema" aria-label="Açık ya da koyu görünüme geç" title="Açık / koyu görünüm">
    <svg class="gunes" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
    <svg class="ay" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>
  </button>
  <details class="menu"><summary>Salonlar</summary><nav aria-label="Ana menü">{nav}</nav></details>
</header>
<main id="icerik">
{DIJITAL_KITAP_2027 if path == "/" else ""}
{HAFIZA_YILBASI_2027 if path == "/" else ""}
{body}
{books.share_bar()}
</main>
<footer class="foot" id="iletisim">
  <div class="foot-in">
    <p class="foot-name">Mustafa Ünal</p>
    <p class="foot-line">Bir ömür, birçok iz. Sergi her zaman açık.</p>
    <p class="foot-wa-row"><a class="foot-wa" href="{WA_URL}" target="_blank" rel="noopener">{WA_IC}<span><b>WhatsApp’tan yazın</b>@mustafaunal_tr</span></a></p>
    <nav aria-label="İletişim">{contact}<a href="{READER}/">ACIPAYAM.com</a><a href="https://eskidenizli.com">Eski Denizli</a></nav>
  </div>
  {"" if CANLI else TEST_NOTE}
</footer>
<a class="wa-yuzen" href="{WA_URL}" target="_blank" rel="noopener" aria-label="WhatsApp’tan bana yazın">{WA_IC}<span>Bana yazın</span></a>
<script src="/assets/site.js?v={ASSET_V}" defer></script>
</body>
</html>
"""


def ph(src, alt, cls="", w=None, h=None, lazy=True):
    dims = f' width="{w}" height="{h}"' if w and h else ""
    return f'<img class="{cls}" src="{src}" alt="{E(alt)}"{dims}{" loading=" + chr(34) + "lazy" + chr(34) if lazy else ""}>'


def label(title, lines, extra=""):
    """Müze duvar etiketi."""
    rows = "".join(f"<span>{E(x)}</span>" for x in lines if x)
    return f'<div class="label"><b>{E(title)}</b>{rows}{extra}</div>'


def salon_head(no, anchor, title, text):
    return (f'<header class="salon-head"><p class="salon-no">Salon {no}</p><h2 id="{anchor}-baslik">{E(title)}</h2>'
            f'<p class="salon-text">{E(text)}</p></header>')


def book(b, series=False):
    soon = b.get("soon")
    sub = (f"Kitap {b['no']}" + (f" · {b['tag']}" if b.get("tag") else "")) if series else b["role"]
    anchor = ' id="eski-denizli"' if b["slug"] == "hatirla-ey-denizli" else ""
    badge = '<span class="rozet">Hazırlanıyor</span>' if soon else '<span class="rozet is-live">Yayında</span>'
    return (f'<li{anchor} class="book{" is-soon" if soon else ""}"><a class="book-link" href="{b["path"]}">'
            f'<span class="spot">{ph(b.get("cover_url") or "/img/kapak/" + b["slug"] + ".webp?v=" + ASSET_V, b["title"] + " kapağı", "cover", 400, 620)}'
            + badge + '</span>'
            f'<span class="book-meta">{E(sub)}</span><span class="book-title">{E(b["title"])}</span>'
            + "".join(f'<span class="book-who"><small>{E(r)}</small> {E(n)}</span>' for r, n in b.get("who", []))
            + f'<span class="book-line">{E(b["line"])}</span></a></li>')

def book_small(b):
    """Seride henüz yayınlanmamış kitap: küçük, ikincil kart."""
    sub = f"Kitap {b['no']}" + (f" · {b['tag']}" if b.get("tag") else "")
    return (f'<li class="kucuk"><a class="kucuk-link" href="{b["path"]}">'
            f'<span class="kucuk-kapak">{ph("/img/kapak/" + b["slug"] + ".webp?v=" + ASSET_V, b["title"] + " kapağı", "cover", 400, 620)}</span>'
            f'<span class="kucuk-govde"><span class="book-meta">{E(sub)}</span><span class="kucuk-baslik">{E(b["title"])}</span>'
            f'<span class="kucuk-satir">{E(b["line"])}</span><span class="kucuk-durum">Hazırlanıyor</span></span></a></li>')


def card(img, kicker, title, text, href, btn, alt=""):
    pic = f'<span class="card-pic">{ph(img, alt or title)}</span>' if img else ""
    return (f'<li class="card"><a href="{E(href)}">{pic}<span class="card-body"><span class="card-kicker">{E(kicker)}</span>'
            f'<b>{E(title)}</b><span class="card-text">{E(text)}</span><span class="btn">{E(btn)}</span></span></a></li>')



YAYIN = {"denizli24haber.com": "Denizli 24 Haber", "denizliekspres.com.tr": "Denizli Ekspres", "denizlimuhabir.com": "Denizli Muhabir",
         "evrensel.net": "Evrensel", "milliyet.com.tr": "Milliyet", "youtube.com": "YouTube · Memleket Kokusu", "instagram.com": "Instagram",
         "facebook.com": "Facebook", "change.org": "Change.org", "d20haber.com": "D20 Haber", "haberler.com": "Haberler.com", "yuzhaber.com.tr": "Yüz Haber"}


def yayin_adi(u):
    h = re.sub(r"^www\.", "", re.sub(r"^https?://", "", u).split("/")[0])
    return YAYIN.get(h, h)


ILGILI = [("Kelekçi", "/kitaplar/kelekcide-yasamak/", "Kelekçi üzerine daha fazla: Kelekçi’de Yaşamak"),
          ("Benlik", READER + "/mahalle/benlik/", "Benlik mahallesi · ACIPAYAM.com")]


def ilgili(cap):
    for k, u, t in ILGILI:
        if k in cap:
            return f'<p class="ilgili"><a href="{u}">{E(t)} →</a></p>'
    return ""

# Keep the original photo files and catalogue numbers; omit these three only from the homepage selection.
SECKI_DISINDA = {"/img/photos/photo-38.webp", "/img/photos/photo-31.webp", "/img/photos/photo-25.webp"}
SECKI_PATH = "/fotograflar/secme-album/"
SOSYAL_ARSIV = "Objektifimden · 2010–2026 sosyal medya fotoğraf arşivimden"

def selection_rows():
    rows = []
    life = {p["img"]: p for p in D["life"]["photos"]}
    for no, p in enumerate(D["photos"], 1):
        if p["img"] not in SECKI_DISINDA:
            rows.append(dict(p, **{"no": no, "cap": life.get(p["img"], {}).get("cap", "")}))
    seen = {p["img"] for p in rows}
    next_no = len(D["photos"]) + 1
    for p in D["life"]["photos"]:
        if p["img"] not in seen and p["img"] not in SECKI_DISINDA:
            rows.append(dict(p, no=next_no))
            seen.add(p["img"])
            next_no += 1
    return rows

def selection_markup(rows):
    items = []
    for p in rows:
        no = p["no"]
        cap = p.get("cap") or ""
        label_text = f"Fotoğraf {no:02d}" + (f" · {cap}" if cap else "")
        items.append(f'<li><button type="button" class="photo" data-full="{E(p["img"])}" data-label="{E(label_text)}" aria-label="{E(label_text)}: büyüt">'
                     f'<span class="mat">{ph(p["img"], cap or p.get("alt") or "Mustafa Ünal fotoğrafı", w=p.get("w"), h=p.get("h"))}</span></button>'
                     f'<p class="tag">No. {no:02d}{" · " + E(cap) if cap else ""}</p>{ilgili(cap) if cap else ""}</li>')
    return "".join(items)

def build_selection():
    rows = selection_rows()
    body = (f'<section class="salon" aria-labelledby="secme-baslik"><header class="salon-head">'
            f'<p class="salon-no">Mustafa Ünal fotoğraf arşivinden</p><h1 id="secme-baslik">Objektifimden: Seçki</h1>'
            f'<p class="salon-text">{len(rows)} fotoğraf. Bir kareye dokunun, albüm içinde gezinin.</p></header>'
            f'<ul class="grid3" data-zoom-group aria-label="Objektifimden seçki albümü">{selection_markup(rows)}</ul>'
            f'<p class="more-link"><a class="btn" href="/objektifimden/">{E(SOSYAL_ARSIV)}</a> <a class="btn btn-line" href="/#fotograflar">Ana sayfaya dön</a></p></section>')
    return layout(SECKI_PATH, "Objektifimden: Seçki · Mustafa Ünal", body, desc="Mustafa Ünal’ın doğa ve yerel yaşam fotoğraflarından seçki.")

def objektifimden_feature():
    """Read the current published gallery's own embedded index on every site build."""
    albums = []
    try:
        raw = (ROOT / "static" / "objektifimden" / "index.html").read_text(encoding="utf-8")
        match = re.search(r'<script[^>]*id="data"[^>]*>(.*?)</script>', raw, re.S)
        data = json.loads(match.group(1)) if match else []
        albums = [a for a in data if isinstance(a, dict) and a.get("key") and int(a.get("count", 0)) > 0]
    except (OSError, ValueError, TypeError, AttributeError):
        albums = []
    # Cover previews are the existing public album covers, not new stock photography.
    desired = ("denizli-gun-batimlari", "gireniz-olukbasi-bozdag-geyran-catak", "facebook-arsiv-97")
    selected = [next((a for a in albums if a["key"] == key), None) for key in desired]
    chosen = [a for a in selected if a]
    chosen += [a for a in albums if a not in chosen][:3-len(chosen)]
    pictures = []
    for a in chosen[:3]:
        src = a.get("hero", "")
        if not re.match(r'^(?:data:image/(?:webp|jpeg|png);base64,|/objektifimden/)', src):
            continue
        pictures.append((src, a["name"]))
    if len(pictures) != 3:
        pictures = [
            ("/img/photos/photo-18.webp", "Denizli"),
            ("/img/photos/photo-07.webp", "Acıpayam Yıkıntı Mahallesi"),
            ("/img/archive-secme/yagmur-duasi-2013.webp", "Kelekçi yağmur duası"),
        ]
    def fmt(n):
        return f"{n:,}".replace(",", ".")
    if albums:
        stats = (f'<div class="obj-stat"><span><strong>{fmt(sum(int(a["count"]) for a in albums))}</strong> fotoğraf</span>'
                 f'<span><strong>{fmt(len(albums))}</strong> albüm</span></div>')
    else:
        stats = '<div class="obj-stat"><span><strong>Fotoğraf albümleri</strong></span></div>'
    gallery = "".join(f'<figure class="obj-frame"><img src="{E(src)}" alt="{E(title)} albümünden" loading="lazy" decoding="async"><figcaption>{E(title)}</figcaption></figure>' for src,title in pictures)
    css = """<style>
    .obj-vitrin{max-width:calc(var(--wide) + 2 * var(--gutter));margin:0 auto clamp(1rem,2vw,1.8rem);padding:0 var(--gutter)}
    .obj-vitrin-link{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:clamp(.9rem,2vw,1.5rem);align-items:center;text-decoration:none;color:var(--isik);border:1px solid rgba(188,197,126,.35);border-radius:1rem;padding:clamp(.7rem,1.7vw,1.15rem);background:linear-gradient(115deg,#263c2c,#1a2b21);box-shadow:0 16px 32px -22px #000a;overflow:hidden}
    .obj-vitrin-link:hover,.obj-vitrin-link:focus-visible{border-color:#b9ca80;outline-offset:3px}
    .obj-copy{min-width:0;padding:clamp(.3rem,1.2vw,.95rem)}
    .obj-kicker{margin:0 0 .35rem;color:#c5cf9b;font:600 .75rem/1.35 var(--sans);letter-spacing:.09em;text-transform:uppercase}
    .obj-heading{margin:.05rem 0 .55rem;font:400 clamp(2.1rem,4.2vw,3.6rem)/1.04 var(--serif);color:#f6ecd6;letter-spacing:0}
    .obj-stat{display:flex;align-items:center;flex-wrap:wrap;gap:.4rem 1.4rem;margin:.5rem 0;color:#d5dfb8;font:500 .88rem/1.3 var(--sans)}
    .obj-stat strong{color:#e4edc3;font:700 clamp(1.2rem,2.5vw,1.85rem)/1.1 var(--sans);margin-right:.12rem;font-variant-numeric:tabular-nums}
    .obj-text{margin:.65rem 0 .8rem;font:400 .98rem/1.5 var(--sans);color:#e0e7d4;max-width:35rem}
    .obj-open{display:inline-flex;align-items:center;gap:.45rem;border-radius:.55rem;background:#c7d197;color:#15241a;padding:.68rem .95rem;font:700 .9rem/1.3 var(--sans)}
    .obj-open::after{content:"→";font-size:1.1em}
    .obj-frames{display:grid;grid-template-columns:2fr 1fr;grid-template-rows:repeat(2,minmax(0,1fr));gap:.45rem;aspect-ratio:2.2/1;min-width:0}
    .obj-frame{position:relative;margin:0;min-width:0;min-height:0;overflow:hidden;border-radius:.4rem;background:#15241a}
    .obj-frame:first-child{grid-row:span 2}
    .obj-frame img{display:block;width:100%;height:100%;object-fit:cover}
    .obj-frame figcaption{position:absolute;bottom:0;left:0;right:0;background:linear-gradient(transparent,#000a);color:#fff;padding:.9rem .5rem .4rem;font:600 clamp(.57rem,.85vw,.78rem)/1.22 var(--sans)}
    :root[data-theme="light"] .obj-vitrin-link{background:linear-gradient(115deg,#f2efe2,#e1e8d4);border-color:#bcc3a1}
    :root[data-theme="light"] .obj-heading,:root[data-theme="light"] .obj-stat strong{color:#253b27}
    :root[data-theme="light"] .obj-kicker,:root[data-theme="light"] .obj-stat,:root[data-theme="light"] .obj-text{color:#405443}
    :root[data-theme="light"] .obj-open{background:#405b32;color:white}
    @media(max-width:760px){.obj-vitrin-link{grid-template-columns:1fr;gap:.65rem}.obj-frames{aspect-ratio:2.25/1}.obj-heading{font-size:2.15rem}.obj-text{font-size:.9rem;margin:.4rem 0 .65rem}.obj-stat{gap:.35rem 1rem}.obj-stat strong{font-size:1.4rem}.obj-kicker{font-size:.68rem}}
    </style>"""
    return (css + '<section class="obj-vitrin" id="objektifimden-vitrin" aria-labelledby="objektifimden-baslik">'
            '<a class="obj-vitrin-link" href="/objektifimden/"><div class="obj-copy">'
            '<p class="obj-kicker">2010–2026 · Sosyal medya fotoğraf arşivimden</p>'
            '<h2 class="obj-heading" id="objektifimden-baslik">Objektifimden</h2>'
            + stats +
            '<p class="obj-text">Yıllar boyunca objektifime yansıyan Denizli, Acıpayam, doğa, insanlar, köy yaşamı ve kültürel etkinlikler. Sosyal medyada paylaştığım fotoğraflardan derlenen albümler.</p>'
            '<span class="obj-open">Albüm arşivimi keşfedin</span></div>'
            f'<div class="obj-frames">{gallery}</div></a></section>')


def zaman_tunelim_feature():
    try:
        path = ROOT / "static" / "zaman-tunelim" / "manifest.json"
        if not path.exists():
            path = path.with_name("data.json")
        data = json.loads(path.read_text(encoding="utf-8"))
        stats = data["stats"]
        count = f'{int(stats["count"]):,}'.replace(",", ".")
        photos = f'{int(stats["photoCount"]):,}'.replace(",", ".")
    except (OSError, ValueError, TypeError, KeyError):
        return ""
    return ('''<style>
    .zt-vitrin{max-width:calc(var(--wide) + 2 * var(--gutter));margin:0 auto clamp(1rem,2vw,1.8rem);padding:0 var(--gutter)}
    .zt-vitrin-link{display:flex;align-items:center;justify-content:space-between;gap:1rem;padding:.85rem clamp(.9rem,2vw,1.6rem);border:1px solid #78835f;border-radius:.8rem;background:#273b2c;color:#f6ecd6;text-decoration:none}
    .zt-vitrin-link:hover,.zt-vitrin-link:focus-visible{border-color:#ccd19d;outline-offset:3px}
    .zt-vitrin-copy{min-width:0}.zt-vitrin-kicker{font:600 .72rem/1.3 var(--sans);color:#c5cf9b;letter-spacing:.05em;margin:0}
    .zt-vitrin-title{font:400 clamp(1.8rem,3vw,2.6rem)/1.1 var(--serif);color:inherit;margin:.24rem 0}
    .zt-vitrin-text{font:400 .87rem/1.45 var(--sans);color:#d4dfc6;margin:.25rem 0}
    .zt-vitrin-open{white-space:nowrap;font:700 .9rem/1.3 var(--sans);color:#25382a;background:#c7d197;border-radius:.5rem;padding:.75rem 1rem}
    :root[data-theme="light"] .zt-vitrin-link{background:#e8ecdd;color:#283e2c;border-color:#c1c6a1}
    :root[data-theme="light"] .zt-vitrin-kicker,:root[data-theme="light"] .zt-vitrin-text{color:#405443}
    :root[data-theme="light"] .zt-vitrin-open{background:#405b32;color:#fff}
    @media(max-width:600px){.zt-vitrin-link{align-items:flex-start;flex-direction:column;gap:.55rem}.zt-vitrin-open{padding:.55rem .8rem}}
    </style><section class="zt-vitrin" aria-labelledby="zt-vitrin-title"><a class="zt-vitrin-link" href="/zaman-tunelim/"><div class="zt-vitrin-copy">
    <p class="zt-vitrin-kicker">2010–2026 · Sosyal medya arşivimden</p><h2 class="zt-vitrin-title" id="zt-vitrin-title">Zaman Tünelim</h2>'''
    + f'<p class="zt-vitrin-text">{count} kayıt · {photos} fotoğraf · Tarihe göre yazılar ve paylaşımlar</p>'
    + '<span class="zt-vitrin-text">Yıl, ay ve gün seçerek geçmişe yolculuk.</span></div><span class="zt-vitrin-open">Arşivi keşfet →</span></a></section>')


def build_home():
    h = D["hero"]
    hero_photo = next((p for p in D["photos"] if "photo-18" in p["img"]), D["photos"][0])   # şimşek
    guide = "".join(f'<li><a href="#{a}"><span>{i}</span>{E(t)}</a></li>' for i, (a, t) in enumerate(SALONS, 1))
    own_books = "".join(book(b, True) for b in SERIES) + "".join(book(b) for b in EDEN)
    others = "".join(book(b) for b in OTHERS)
    photo_rows = selection_rows()
    photos = selection_markup(photo_rows)
    tl = ""
    for t in D["timeline"]:
        links = "".join(f'<a href="{E("/gameks/" if l["href"] == "#gameks" else l["href"])}">{E(l["label"])}</a>' for l in t["links"])
        pic = f'<span class="tl-pic{" is-logo" if t["logo"] else ""}">{ph(t["img"], t["title"])}</span>' if t["img"] else '<span class="tl-pic is-empty"></span>'
        tl += (f'<li><p class="tl-year">{" ".join(E(x) for x in t["time"])}</p><div class="tl-text"><h3>{E(t["title"])}</h3><p>{E(t["text"])}</p>'
               f'{f"<p class=links>{links}</p>" if links else ""}</div>{pic}</li>')
    n = D["nature"]
    nature_links = "".join(f'<li><a href="{E(l["href"])}">{E(l["label"])}</a></li>' for l in n["links"])
    g = D["gameks"]
    works = "".join(
        card(w["img"], w["kicker"], w["title"].replace("GAMEKS — Bilişimden Üretime", "GAMEKS"), w["text"],
             "/gameks/" if w["link"]["href"] == "#gameks" else w["link"]["href"],
             "Tarihçeyi oku" if w["link"]["href"] == "#gameks" else w["link"]["label"])
        for w in D["works"])
    press = "".join(
        f'<div class="press-col"><h3>{E(gr["title"])}</h3><ul>' + "".join(f'<li><a href="{E(l["href"])}">{E(l["label"])}<small class="yayin">{E(yayin_adi(l["href"]))}</small></a></li>' for l in gr["links"]) + "</ul></div>"
        for gr in D["press"]["groups"])
    a = D["about"]
    VIDEOS = json.loads((ROOT / "data" / "videolar.json").read_text(encoding="utf-8"))
    VID = lambda v: f'<li>{books.yt(v["id"], v["title"])}<p class="ses-t"><b>{E(v["title"])}</b><span>{E(v["by"])}</span></p></li>'
    from urllib.parse import quote
    alinti = "".join(
        f'<li><button type="button" class="photo alinti-k" data-full="{q["img"]}" data-label="{E(q["title"])} · {E(q["author"])}" aria-label="Alıntı kartını büyüt">'
        f'<img src="{q["img"]}" alt="“{E(q["text"])}” · {E(q["title"])}, {E(q["author"])}" width="1080" height="1080" loading="lazy"></button>'
        f'<p class="alinti-act"><a href="https://wa.me/?text={quote("“" + q["text"] + "” " + q["title"] + ", " + q["author"] + " · " + ORIGIN + q["url"])}" target="_blank" rel="noopener">WhatsApp’ta paylaş</a>'
        f'<a href="{q["url"]}">Bölümü oku →</a></p></li>'
        for q in json.loads((ROOT / "data" / "alintilar.json").read_text(encoding="utf-8")))
    body = f"""
<section class="hero">
  <div class="hero-text">
    <p class="hero-roles"><span>Hafıza derleyicisi<i aria-hidden="true">·</i>Doğa fotoğrafçısı</span><span>Çevre savunucusu<i aria-hidden="true">·</i>Yazar</span></p>
    <h1 class="hero-motto">Bir ömür, birçok iz.</h1>
    <p class="hero-lead">Kendi hafızasını ve memleketinin hafızasını yazıya, fotoğrafa ve arşive dönüştürüyor. Kaybolmaya yüz tutmuş sesleri, yüzleri ve yerleri, Acıpayam’dan Denizli’ye, kayda geçiriyor.</p>
    <p class="hero-actions"><a class="btn" href="#kitaplar">Kitaplarım</a><a class="btn btn-line" href="/objektifimden/">Objektifimden</a></p>
    {books.share_mini()}
  </div>
  <figure class="hero-portrait hero-film" id="tanitim-filmi" aria-label="Mustafa Ünal tanıtım filmi">
    <div class="hero-film-stage" data-film-player>
      <span class="halo" aria-hidden="true"></span>
      <img src="{h["portrait"]}" alt="Mustafa Ünal" width="700" height="700">
      <video id="site-intro-video" preload="none" playsinline webkit-playsinline disablepictureinpicture disableremoteplayback width="1920" height="1080" aria-label="Mustafa Ünal tanıtım filmi, 45 saniye" poster="{h["portrait"]}">
        <source src="/filmler/mustafa-unal-site-tanitimi.mp4?v=20261224-mu45" type="video/mp4">
      </video>
      <button type="button" class="hero-film-start" data-film-start aria-controls="site-intro-video" aria-label="Tanıtım filmini oynat" hidden><span aria-hidden="true">▶ Tanıtım filmi</span></button>
      <div class="site-film-buttons" data-film-controls hidden>
        <button type="button" data-film-toggle aria-controls="site-intro-video" aria-label="Oynat"><span data-film-play-icon><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path fill="currentColor" d="M8 5v14l11-7z"/></svg></span><span data-film-pause-icon hidden><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path fill="currentColor" d="M7 5h4v14H7zm6 0h4v14h-4z"/></svg></span></button>
        <input type="range" data-film-seek min="0" max="45" value="0" step="0.1" aria-label="Videoda ilerle" disabled>
        <button type="button" data-film-mute aria-controls="site-intro-video" aria-label="Sesi kapat"><span data-film-sound-icon><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path fill="currentColor" d="M3 9h4l5-4v14l-5-4H3zm11-1a4 4 0 010 8v-2a2 2 0 000-4zm2-4a8 8 0 010 16v-2a6 6 0 000-12z"/></svg></span><span data-film-muted-icon hidden><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path fill="currentColor" d="M3 9h4l5-4v14l-5-4H3zm12 .3 2 2 2-2 1.4 1.4-2 2 2 2L19 16l-2-2-2 2-1.4-1.3 2-2-2-2z"/></svg></span></button>
      </div>
      <button type="button" class="hero-film-full" data-film-full aria-controls="site-intro-video" aria-label="Tam ekran" title="Tam ekran" hidden><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path d="M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
      <p class="site-film-status" data-film-status role="status" hidden></p>
    </div>
    <noscript><p><a href="/filmler/mustafa-unal-site-tanitimi.mp4?v=20261224-mu45">Tanıtım filmini izle</a></p></noscript>
  </figure>
</section>
<script src="/assets/site-intro-film.js?v={ASSET_V}" defer></script>
{objektifimden_feature()}
{zaman_tunelim_feature()}

<section class="salon" id="kitaplar" aria-labelledby="kitaplar-baslik">
  <h2 id="kitaplar-baslik" class="book-section-title">Kitaplar</h2>
  <div class="devam-yer devam-yer-mu" data-devam-yer></div>
  <p class="kit-ust"><a class="btn" href="/kitaplar/icimde-kalan-cocuk/">Seriye <em>İçimde Kalan Çocuk</em> ile başlayın →</a><a class="btn btn-line" href="/yazilar/">Yazı defteri</a></p>
  <style>
    #kitaplar .kitap-rafi {{ grid-template-columns:repeat(4,minmax(0,1fr));gap:clamp(1rem,2.1vw,1.8rem);align-items:stretch; }}
    #kitaplar .kitap-rafi .book {{ min-width:0; }}
    #kitaplar .kitap-rafi .book .spot {{ padding:.8rem .65rem 1rem; }}
    #kitaplar .kitap-rafi .book .cover {{ display:block;width:100%;aspect-ratio:400/620;object-fit:contain; }}
    #kitaplar .kitap-rafi .book.is-soon .cover {{ filter:none; }}
    #kitaplar .kitap-rafi .rozet {{ position:absolute;left:.65rem;top:.8rem;bottom:auto;transform:none;max-width:calc(100% - 1.3rem);white-space:normal;letter-spacing:.05em;font-size:clamp(.58rem,1vw,.76rem);padding:.48rem .6rem;border-radius:0 0 5px 0;background:#883a28;color:#fff !important;text-align:left; }}
    #kitaplar .kitap-rafi .rozet.is-live {{ background:#e2f2db;color:#205d31 !important; }}
    #kitaplar .kitap-rafi .book {{ display:flex;flex-direction:column; }}
    #kitaplar .kitap-rafi .book-link {{ height:auto;flex:1; }}
    #kitaplar .kitap-rafi .book-link:hover .rozet {{ transform:translateY(-6px); }}
    #kitaplar .kitap-rafi .book-meta {{ white-space:normal;overflow:visible;text-overflow:clip;min-height:1.15em;margin-top:.7rem;font-size:.72rem;letter-spacing:.09em; }}
    #kitaplar .kitap-rafi .book-title {{ font-size:clamp(1.05rem,1.6vw,1.35rem); }}
    #kitaplar .kitap-rafi .book-line {{ font-size:.9rem;line-height:1.45;margin-bottom:.5rem; }}
    #kitaplar .kitap-rafi .book-act {{ font-size:.8rem;padding:.55rem .7rem; }}
    #kitaplar .kitap-rafi #eski-denizli {{ scroll-margin-top:6rem; }}
    #kitaplar .kitap-rafi + .row-title {{ margin-top:2rem; }}
    @media(max-width:760px) {{ #kitaplar .kitap-rafi {{ grid-template-columns:repeat(2,minmax(0,1fr));gap:1.3rem .8rem; }} #kitaplar .kitap-rafi .book .spot {{ padding:.55rem .35rem .8rem; }} #kitaplar .kitap-rafi .rozet {{ left:.35rem;top:.55rem;max-width:calc(100% - .7rem); }} #kitaplar .kitap-rafi .book-line {{ font-size:.84rem; }} }}
  </style>
  <section class="bk-panel" id="hatirla-ey-denizli-tanitim" aria-labelledby="hatirla-film-baslik" style="max-width:740px;margin:1.2rem 0 1.8rem;padding:1rem 0">
    <p style="color:#27834e;font-weight:700;margin:0 0 .4rem">YAYINDA · 29 bölüm · 713 sayfa</p>
    <h3 id="hatirla-film-baslik" style="margin:0 0 .65rem">Hatırla Ey Denizli · Kitap tanıtımı</h3>
    <video controls playsinline preload="metadata" width="1280" height="720" style="display:block;width:100%;height:auto;background:#171b1c;border-radius:.4rem" poster="https://eskidenizli.com/img/hatirla-ey-denizli-3b.webp?v=20261224" aria-label="Hatırla Ey Denizli sesli tanıtım videosu"><source src="https://eskidenizli.com/filmler/hatirla-ey-denizli-tanitim.mp4" type="video/mp4"></video>
    <p style="margin:.65rem 0"><a href="/kitaplar/hatirla-ey-denizli/">Kitabı oku ve indir →</a></p>
  </section>
  <h3 class="row-title">Kitaplarım <span>{len(SERIES)+len(EDEN)} kitap · <a href="/uslu-anlatilar/">US’lu Anlatılar serisi</a></span></h3>
  <ol class="shelf kitap-rafi" aria-label="Mustafa Ünal’ın kitapları">{own_books}</ol>
  <h3 class="row-title">Editörlüğünü yaptığım kitaplar</h3>
  <ul class="shelf kitap-rafi" aria-label="Editörlüğünü yaptığım kitaplar">{others}</ul>
  <h3 class="row-title" id="yazilar">Yazı defteri <span>Kitap dışındaki kısa yazılar</span></h3>
  <ul class="yz-list yz-ana">{"".join(f'<li><a href="/yazilar/{y["slug"]}/"><span class="yz-t">{E(y["date"])}</span><b>{E(y["title"])}</b><span>{E(y["ozet"])}</span></a></li>' for y in YAZILAR[:3])}</ul>
  <p class="more-link"><a href="/yazilar/">Bütün yazılar</a></p>
  <h3 class="row-title" id="alintilar">Kitaplardan <span>Bir cümle, bir kitap. Kartı paylaşın; okuyan bölüme ulaşsın.</span></h3>
  <ul class="alinti-list">{alinti}</ul>
</section>

<section class="salon salon-ses" id="ses" aria-labelledby="ses-baslik">
  <header class="salon-head"><p class="salon-no">Ara salon</p><h2 id="ses-baslik">Sesli ve görüntülü</h2>
    <p class="salon-text">Memleket Kokusu kanalından: şiirler, şarkı sözleri ve memleket üzerine kayıtlar. Bir videoya dokunun, burada oynasın.</p></header>
  <ul class="ses-list">{"".join(VID(v) for v in VIDEOS[:6])}</ul>
  {f'<details class="ses-daha"><summary>Bütün videolar ({len(VIDEOS)})</summary><ul class="ses-list">{"".join(VID(v) for v in VIDEOS[6:])}</ul></details>' if len(VIDEOS) > 6 else ""}
  <p class="more-link"><a class="btn btn-line" href="https://www.youtube.com/@memleketkokusu" rel="noopener">Memleket Kokusu kanalının tamamı</a></p>
</section>

<section class="salon" id="fotograflar" aria-labelledby="fotograflar-baslik">
  {salon_head(2, "fotograflar", "Fotoğraflar", "Yaklaşık 250 bin kareden küçük bir seçki. Bir kareye dokunun; büyür, oklarla gezilir.")}
  <p class="more-link"><a class="btn btn-line" href="/objektifimden/">Tüm Objektifimden albümleri →</a></p>
  <h3 class="row-title"><a href="{SECKI_PATH}">Objektifimden: Seçki</a> <span>{len(photo_rows)} fotoğraf · Doğa ve yerel yaşam</span></h3>
  <ul class="grid3" data-zoom-group aria-label="Objektifimden seçki albümü">{photos}</ul>
  <p class="more-link"><a class="btn btn-line" href="{E(D['photos_link']['href'])}">{E(D['photos_link']['label'])}</a></p>
</section>

<section class="salon" id="mazi" aria-labelledby="mazi-baslik">
  {salon_head(3, "mazi", "Mazi", "Bugünden geriye: 2026’dan Balkıca’ya uzanan yol.")}
  <ol class="years">{tl}</ol>
</section>

<section class="salon" id="doga" aria-labelledby="doga-baslik">
  {salon_head(4, "doga", "Doğa", "Fotoğraf bazen itirazın kaydıdır.")}
  <div class="split">
    <figure class="framed"><span class="mat">{ph(n["img"], n["cap"], lazy=False)}</span>
      <figcaption><span class="label"><b>Dalaman Çayı, Saimin Köprüsü</b><span>2016 · Fotoğraf: çeken kişi bilinmiyor</span></span></figcaption></figure>
    <div><p class="body-text">{E(n["text"])}</p><h3 class="list-title">Basında</h3><ul class="link-list">{nature_links}</ul></div>
  </div>
</section>

<section class="salon" id="calismalar" aria-labelledby="calismalar-baslik">
  {salon_head(5, "calismalar", "Çalışmalar", "Ayrı projeler değil, ortak bir emek.")}
  <ul class="cards">{works}</ul>
</section>

<section class="salon" id="basin" aria-labelledby="basin-baslik">
  {salon_head(6, "basin", "Basın ve arşiv", D["press"]["text"])}
  <div class="press">{press}</div>
</section>

<section class="salon" id="hakkimda" aria-labelledby="hakkimda-baslik">
  {salon_head(7, "hakkimda", "Hakkımda", "")}
  <div class="split about">
    <figure class="framed oval"><span class="mat">{ph(a["img"], "Fotoğraf makinesiyle Mustafa Ünal")}</span></figure>
    <div>{"".join(f'<p class="body-text">{E(p)}</p>' for p in a["text"])}
      <p class="now"><b>Şu sıralar</b> {E(a["now"])}</p>
      <blockquote>{E(a["quote"])}</blockquote></div>
  </div>
  <p class="hero-film-credit">45 saniyelik tanıtım filmi · Görseller: Mustafa Ünal’ın yayımlanmış fotoğraf ve kitap arşivi. Fon: önceki Çameli Arabası tanıtımındaki gitar kesitleri; yapay seslendirme kullanılmıştır.</p>
</section>
"""
    return layout("/", "Mustafa Ünal — Bir ömür, birçok iz.", body, cls="home")


def build_gameks():
    g = D["gameks"]
    items = ""
    for x in g["history"]:
        imgs = "".join(f'<span class="tl-pic{" is-logo" if i["logo"] else ""}">{ph(i["src"], x["title"])}</span>' for i in x["imgs"])
        links = "".join(f'<a href="{E(l["href"])}">{E(l["label"])}</a>' for l in x["links"])
        cap = f'<p class="note">{E(x["note"])}</p>' if x["note"] else ""
        if not imgs:
            imgs = '<span class="tl-pic is-empty"></span>'
        items += (f'<li><p class="tl-year">{" ".join(E(t) for t in x["time"])}</p><div class="tl-text"><h3>{E(x["title"])}</h3>'
                  + "".join(f"<p>{E(p)}</p>" for p in x["text"]) + cap + (f"<p class=links>{links}</p>" if links else "") + f"</div>{imgs[:imgs.find('</span>')+7] if 'tl-pic' in imgs else imgs}</li>")
    body = f"""
<section class="lobby lobby-gameks">
  <figure class="framed hero-frame logo-frame"><span class="mat">{ph(g['logo'], 'GAMEKS logosu', lazy=False)}</span>
    <figcaption>{label("GAMEKS", ["1999 sonu – bugün", "Bilişim · danışmanlık · üretim"])}</figcaption></figure>
  <div class="lobby-text"><p class="salon-no">Özel salon</p><h1>Bilişimden<br>üretime.</h1><p class="lobby-lead">{E(g['lead'])}</p>
    <p class="lobby-lead">{" ".join(E(p) for p in g['intro'])}</p></div>
</section>
<section class="salon"><ol class="years">{items}</ol>
  <p class="more-link"><a href="/">Sergiye dön</a> · <a href="/kitaplar/adi-konmamis-islere-don-bicen-adam/">Kitap: Adı Konmamış İşlere Don Biçen Adam</a></p></section>"""
    return layout("/gameks/", "GAMEKS: Bilişimden üretime · Mustafa Ünal", body, desc=g["lead"], cls="page-gameks")




def build_seri():
    """US’lu Anlatılar: altı kitaplık serinin okuma sırası."""
    us = "/kitaplar/icimde-kalan-cocuk/bolum/03/"
    rows = ""
    for i, b in enumerate(SERIES):
        soon = b.get("soon")
        durum = "Hazırlanıyor" if soon else "Yayında"
        etiket = f"Kitap {b['no']}" + (f" · {b['tag']}" if b.get("tag") else "")
        acts = (f'<a class="btn btn-line" href="{b["path"]}">Kitabın sayfası</a>' if soon else
                f'<a class="btn" href="{b["path"]}bolum/01/">Okumaya başla</a><a class="btn btn-line" href="{b["path"]}">Kitabın sayfası</a>')
        rows += (f'<li class="seri-k{" is-soon" if soon else ""}"><span class="seri-adim" aria-hidden="true">{b["no"]}</span>'
                 f'<a class="seri-kapak" href="{b["path"]}">{ph("/img/kapak/" + b["slug"] + ".webp?v=" + ASSET_V, b["title"] + " kapağı", "", 400, 620)}</a>'
                 f'<div class="seri-yazi"><p class="seri-et">{E(etiket)} <span class="seri-durum">{durum}</span></p><h2>{E(b["title"])}</h2>'
                 f'<p>{E(b["line"])}</p><p class="seri-act">{acts}</p></div></li>')
    yayinda = sum(1 for b in SERIES if not b.get("soon"))
    body = f"""
<section class="lobby seri-lobi">
  <div class="lobby-text"><p class="salon-no">Altı kitaplık seri</p><h1>US’lu Anlatılar</h1>
    <p class="lobby-lead">Çocukluktan bugüne bir ömrün anlatısı. Her kitap tek başına okunabilir; sırayla okuyan, bir hayatın nasıl bir düşünme biçimine dönüştüğünü izler. Şu an {yayinda} kitap yayında, {len(SERIES) - yayinda} kitap hazırlanıyor.</p>
    <blockquote class="seri-soz"><p>Us, akıldır. Ama benim için yalnızca düşünmek değildir. Sorgulamaktır, merak etmektir, bilmediğini kabul edebilmektir.</p>
      <p>“Us” kelimesini seçmemin bir başka nedeni de ismimle ilgili: Mustafa Ünal. U ve S…</p>
      <cite>İçimde Kalan Çocuk, “US Nedir?” · <a href="{us}">Bölümün tamamını okuyun</a></cite></blockquote>
    {books.share_mini()}</div>
</section>
<section class="salon seri-salon" aria-label="Okuma sırası">
  <p class="salon-no">Okuma sırası</p>
  <ol class="seri-yol">{rows}</ol>
  <p class="more-link"><a href="/#kitaplar">Bütün kitaplar</a></p>
</section>"""
    return layout("/uslu-anlatilar/", "US’lu Anlatılar: altı kitaplık seri · Mustafa Ünal", body,
                  desc="Mustafa Ünal’ın altı kitaplık US’lu Anlatılar serisi: okuma sırası, yayımlananlar ve hazırlananlar.", cls="page-seri")


YAZILAR = json.loads((ROOT / "data" / "yazilar.json").read_text(encoding="utf-8"))


def build_yazilar(write):
    """Yazı defteri: kitap dışındaki kısa yazılar."""
    def blok(x):
        if x["k"] == "not":
            return f'<p class="yazi-not">{E(x["t"])}</p>'
        if x["k"] == "belge":
            return '<blockquote class="belge">' + "".join(f"<p>{E(p)}</p>" for p in x["t"]) + "</blockquote>"
        return f"<p>{E(x['t'])}</p>"
    for y in YAZILAR:
        body = f"""<article data-kaynak="mustafaunal.tr" class="yazi">
  <p class="salon-no"><a href="/yazilar/">Yazı defteri</a> · {E(y["date"])}</p>
  <h1>{E(y["title"])}</h1>
  <p class="yazi-konu">{E(y["konu"])}</p>
  {books.share_mini()}
  <div class="yazi-metin">{"".join(blok(x) for x in y["blocks"])}</div>
  {(f'<h2 class="yazi-vid-b">Videoda: {E(y["video"]["title"])}</h2>' + books.yt(y["video"]["id"], y["video"]["title"])) if y.get("video") else ""}
  <p class="yazi-imza">Mustafa Ünal · {E(y["date"])}</p>
  <p class="more-link"><a href="/yazilar/">Bütün yazılar</a> · <a href="/">Sergiye dön</a></p>
</article>"""
        write(f"/yazilar/{y['slug']}/", layout(f"/yazilar/{y['slug']}/", f"{y['title']} · Mustafa Ünal", body, desc=y["ozet"], cls="page-yazi"))
    li = "".join(f'<li><a href="/yazilar/{y["slug"]}/"><span class="yz-t">{E(y["date"])}</span><b>{E(y["title"])}</b><span>{E(y["ozet"])}</span></a></li>' for y in YAZILAR)
    body = f"""<section class="lobby seri-lobi"><div class="lobby-text"><p class="salon-no">Kitap dışında</p><h1>Yazı defteri</h1>
  <p class="lobby-lead">Yıllar içinde yazılmış kısa yazılar, denemeler ve notlar. Eskiler bulundukça eklenir.</p></div></section>
<section class="salon seri-salon"><ul class="yz-list">{li}</ul></section>"""
    write("/yazilar/", layout("/yazilar/", "Yazı defteri · Mustafa Ünal", body, desc="Mustafa Ünal’ın kitap dışındaki kısa yazıları.", cls="page-yazi"))


def _strip(h):
    h = re.sub(r"<(script|style|svg|nav|aside|button)\b.*?</\1>", " ", h, flags=re.S)
    h = re.sub(r"<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", html.unescape(h)).strip()


def write_search_index():
    """Site içi arama için dizin: /veri/ara.json"""
    items = []
    for f in sorted(OUT.rglob("index.html")):
        rel = "/" + str(f.parent.relative_to(OUT)).replace("\\", "/")
        rel = "/" if rel == "/." else rel + "/"
        t = f.read_text(encoding="utf-8")
        if 'http-equiv="refresh"' in t or rel.endswith("/pdf/") or rel in {"/ara/", "/album-yonetimi/"}:
            continue
        if rel == "/":
            for m in re.finditer(r'<section[^>]*\bid="([^"]+)"[^>]*>(.*?)</section>', t, re.S):
                h2 = re.search(r"<h2[^>]*>(.*?)</h2>", m.group(2), re.S)
                if h2:
                    items.append({"u": "/#" + m.group(1), "t": _strip(h2.group(1)), "k": "Ana sayfa", "b": "", "x": _strip(m.group(2))})
            continue
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S)
        title = _strip(h1.group(1)) if h1 else ""
        band = re.search(r'class="r-band"[^>]*><a [^>]*>.*?>([^<]+)</a>', t, re.S)
        book = band.group(1).strip() if band else ""
        govde = re.search(r'<div class="text"[^>]*>(.*?)</div>\s*(?:<section|<aside|<nav|</article>)', t, re.S) or \
            re.search(r'<div class="yazi-metin">(.*?)</div>', t, re.S)
        if govde:
            text = _strip(govde.group(1))
        else:
            m = re.search(r'<main id="icerik">(.*)</main>', t, re.S)
            gv = re.sub(r'<section class="(bk-series|more-books|bk-toc)".*?</section>|<a class="ba".*?</a>', " ", m.group(1), flags=re.S) if m else ""
            text = _strip(re.sub(r'<(figure|form|dialog)\b.*?</\1>|<div class="(share-mini|tools|dinle-kutu|uc-yol)".*?</div>', " ", gv, flags=re.S))
        text = re.sub(r"\b(Yazı boyutu|A−|A\+|İçindekiler|Paylaş:|WhatsApp|Facebook|Bu bölümü dinleyin|Okumaya başla|Bütün kitaplar)\b", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        text = re.sub(r"^([A-ZÇĞİÖŞÜ]) (?=[a-zçğıöşü])", r"\1", text)
        parts = rel.strip("/").split("/")
        if rel.startswith("/kitaplar/") and len(parts) == 2:
            kind = "Kitap"
        elif rel.startswith("/kitaplar/"):
            kind = "Bölüm"
        elif rel.startswith("/yazilar/") and len(parts) == 2:
            kind = "Yazı"
        else:
            kind = "Sayfa"
        if title and title in text[:len(title) + 40]:
            text = text[text.index(title) + len(title):].strip()
        items.append({"u": rel, "t": title, "k": kind, "b": book, "x": text})
    (OUT / "veri").mkdir(exist_ok=True)
    (OUT / "veri" / "ara.json").write_text(json.dumps(items, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return len(items)


def build_ara():
    body = """<section class="ara-sayfa">
  <p class="salon-no">Arama</p><h1>Ne arıyorsunuz?</h1>
  <p class="ara-lead">Kitapların bütün bölümlerinde ve sergideki salonlarda arayın.</p>
  <form class="ara-form" role="search" action="/ara/"><label class="sr-only" for="ara-q">Aranacak kelime</label>
    <input type="search" id="ara-q" name="q" placeholder="Bir isim, yer, kelime… (ör. Balkıca)" autocomplete="off" enterkeyhint="search">
    <button type="submit" class="btn">Ara</button></form>
  <p class="ara-durum" id="ara-durum" aria-live="polite">En az iki harf yazın.</p>
  <div id="ara-sonuc"></div>
</section>"""
    (OUT / "ara").mkdir(exist_ok=True)
    (OUT / "ara" / "index.html").write_text(layout("/ara/", "Sitede ara · Mustafa Ünal", body, desc="mustafaunal.tr içinde arama", cls="page-ara"), encoding="utf-8")

def write_sitemap():
    """Google için site haritası: yönlendirme sayfaları hariç bütün sayfalar."""
    from datetime import date
    today = date.today().isoformat()
    urls = []
    for f in sorted(OUT.rglob("index.html")):
        t = f.read_text(encoding="utf-8", errors="ignore")
        if 'http-equiv="refresh"' in t or 'name="robots" content="noindex"' in t:
            continue
        rel = "/" + str(f.parent.relative_to(OUT)).replace("\\", "/")
        rel = "/" if rel == "/." else rel + "/"
        pr = "1.0" if rel == "/" else ("0.5" if "/bolum/" in rel else "0.8")
        urls.append(f"  <url><loc>{ORIGIN}{rel}</loc><lastmod>{today}</lastmod><priority>{pr}</priority></url>")
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n", encoding="utf-8")
    if CANLI:
        with open(OUT / "robots.txt", "a") as r:
            r.write(f"Sitemap: {ORIGIN}/sitemap.xml\n")
    return len(urls)

def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)
    import album_admin
    album_admin.write_overlay(OUT, ROOT / "data" / "album-yonetim-istekleri")
    zt_manifest = OUT / "zaman-tunelim" / "manifest.json"
    zt_page = OUT / "zaman-tunelim" / "index.html"
    if zt_manifest.exists() and zt_page.exists():
        import hashlib
        version = hashlib.sha256(zt_manifest.read_bytes()).hexdigest()[:16]
        zt_page.write_text(zt_page.read_text(encoding="utf-8").replace("__ZT_MANIFEST_V__", version), encoding="utf-8")
    shutil.copytree(ROOT / "assets", OUT / "assets")
    sw = (ROOT / "static" / "sw.tmpl.js").read_text().replace("__A__", ASSET_V).replace("__V__", "v" + ASSET_V)
    (OUT / "sw.js").write_text(sw)
    (OUT / "sw.tmpl.js").unlink(missing_ok=True)
    if not CANLI:
        (OUT / "CNAME").write_text("mustafaunal.gunerunal.com.tr\n")
    (OUT / ".nojekyll").write_text("")
    (OUT / "robots.txt").write_text("User-agent: *\n" + ("Allow: /\n" if CANLI else "Disallow: /\n"))
    (OUT / "index.html").write_text(build_home(), encoding="utf-8")
    def write(path, content):
        f = OUT / path.lstrip("/") / "index.html"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(content, encoding="utf-8")
    print("kitap sayfası:", books.build_all(write, layout))
    (OUT / "gameks").mkdir()
    (OUT / "gameks" / "index.html").write_text(build_gameks(), encoding="utf-8")
    write("/uslu-anlatilar/", build_seri())
    write(SECKI_PATH, build_selection())
    build_yazilar(write)
    nf = layout("/404", "Sayfa bulunamadı · Mustafa Ünal",
                '<section class="lobby"><div class="lobby-text"><p class="salon-no">Kayıp eser</p><h1>Bu salon boş.</h1>'
                '<p class="lobby-lead">Aradığınız sayfa taşınmış olabilir. <a href="/">Sergi girişine dönün.</a></p></div></section>')
    (OUT / "404.html").write_text(nf, encoding="utf-8")
    build_ara()
    print("site üretildi →", OUT, "· arama dizini:", write_search_index(), "· site haritası:", write_sitemap(), "adres")


if __name__ == "__main__":
    main()

