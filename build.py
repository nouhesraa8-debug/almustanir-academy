# -*- coding: utf-8 -*-
"""بناء موقع أكاديمية المستنير (ملفات ثابتة) — يُشغَّل من /workspace/mustanir-site."""
import json, shutil, pathlib, sys, re, hashlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from content import SITE, MATNS, CATALOG, ARTICLES, SHARH, LIB_NAME, HIDDEN_CATS
import sections
import students as students_pages
import qpages

ROOT = pathlib.Path(__file__).parent
PUB = ROOT / "public"
BASE_URL = "https://almustanir-academy-cdd.pages.dev"
DATA = ROOT / "data"

def _asset_ver(*names):
    """بصمة قصيرة لملفات الأصل عشان المتصفح ما يخدمش نسخة قديمة من الكاش."""
    h = hashlib.md5()
    for n in names:
        p = PUB / "assets" / n
        if p.exists():
            h.update(p.read_bytes())
    return h.hexdigest()[:8]

ASSET_VER = _asset_ver("site.css")
JS_VER = _asset_ver("motion.js")

def to_ar(n):
    return str(n).translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))

def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def rosette(cls="rosette", size=""):
    petals = "".join(f'<use href="#pt" transform="rotate({a} 100 100)"/>' for a in range(0,360,22))
    return (f'<svg class="{cls}" viewBox="0 0 200 200" aria-hidden="true" {size}>'
            f'<defs><path id="pt" d="M100 100 C 90 78 90 60 100 44 C 110 60 110 78 100 100 Z"/></defs>'
            f'<g fill="none" stroke="currentColor" stroke-width="1.4" opacity=".85">{petals}'
            f'<circle cx="100" cy="100" r="18"/><circle cx="100" cy="100" r="7"/>'
            f'<circle cx="100" cy="100" r="62" stroke-dasharray="2 5"/></g></svg>')

def divider():
    return ('<div class="wrap"><svg class="orn" width="180" height="18" viewBox="0 0 180 18" aria-hidden="true">'
            '<g stroke="currentColor" stroke-width="1.2" fill="none">'
            '<path d="M0 9 H64 M116 9 H180"/><path d="M90 2 L97 9 L90 16 L83 9 Z"/>'
            '<circle cx="72" cy="9" r="2.2"/><circle cx="108" cy="9" r="2.2"/></g></svg></div>')

NAV = [("index.html", "الرئيسية"), ("mutoon/", "المتون"), ("books/", "الكتب"), ("quran/", "المصحف"), ("durus/", "الدروس"),
       ("board/", "السبورة"), ("videos/", "الحلقات"),
       ("games/", "الألعاب"), ("students/", "حسابي"), ("mawdoo3/", "المقالات"), ("links/", "الروابط"),
       ("about", "عن الأكاديمية")]

def page(title, body, active="", desc="", rel="", extra_head="", extra_js="", rich=False, bodycls=""):
    BASE = BASE_URL
    RICH_JS = ('<script src="%sassets/vendor/gsap.min.js"></script>'
               '<script src="%sassets/vendor/ScrollTrigger.min.js"></script>'
               '<script src="%sassets/vendor/lenis.min.js"></script>'
               '<script src="%sassets/motion.js?v=%s"></script>' % (rel, rel, rel, rel, JS_VER)) if rich else ""
    cur = ' aria-current="page"'
    nav = "".join(
        '<a href="%s%s"%s>%s</a>' % (rel, h, cur if h.rstrip("/") == active.rstrip("/") else "", t)
        for h, t in NAV)
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc or SITE['tagline']}">
<meta name="theme-color" content="#0d4836">
<link rel="icon" href="{rel}assets/logo.png">
<link rel="apple-touch-icon" href="{rel}assets/logo.png">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc or SITE['tagline']}">
<meta property="og:image" content="{BASE}/assets/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{BASE}/assets/og.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Amiri:ital,wght@0,400;0,700;1,400&family=Cairo:wght@400;600;700;800;900&family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet">
<script>document.documentElement.className+=" js";</script>
<noscript><style>.reveal,.rv-i,.mask,.plx{{opacity:1!important;transform:none!important;animation:none!important;clip-path:none!important;will-change:auto!important}}html body{{animation:none!important}}.hdprog,#prog{{display:none!important}}</style></noscript>
<link rel="stylesheet" href="{rel}assets/site.css?v={ASSET_VER}">
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-6313865773401243" crossorigin="anonymous"></script>
{extra_head}</head>
<body class="{bodycls}">
<a class="skip" href="#main">تخطَّ إلى المحتوى</a>
<header class="site">
  <div class="wrap bar">
    <a class="brand" href="{rel}">
      <img class="brand-logo" src="{rel}assets/logo.png" alt="شعار أكاديمية المستنير" width="40" height="40">
      <span>أكاديمية المستنير<small>لتحفيظ القرآن الكريم والعلوم الشرعية</small></span>
    </a>
    <input type="checkbox" id="navt" class="navt" aria-hidden="true">
    <label for="navt" class="burger" aria-label="فتح القائمة"><span></span><span></span><span></span></label>
    <nav class="main" aria-label="التنقل الرئيسي">{nav}</nav>
    <a class="btn small acct-btn" id="acctBtn" href="{rel}students/"><svg class="ic" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4.5 20.5c0-4.1 3.4-7.5 7.5-7.5s7.5 3.4 7.5 7.5"/></svg><span class="acct-lg">تسجيل الدخول</span><span class="acct-sm">دخول</span></a>
    <a class="btn gold small board-btn" href="{SITE['board']}" target="_blank" rel="noopener">السبورة</a>
  </div>
</header>
{ACCT_JS}
<main id="main">
{body}
</main>
<footer class="site">
  <div class="wrap">
    <div class="foot-grid">
      <div class="foot-brand">
        <img src="{rel}assets/logo.png" alt="" width="52" height="52">
        <div><strong>{SITE['full']}</strong><small>{SITE['tagline']}</small></div>
      </div>
      <div class="foot-links">
        <a href="{rel}mutoon/">المتون</a>
        <a href="{rel}books/">الكتب</a>
        <a href="{rel}quran/">المصحف</a>
        <a href="{rel}durus/">الدروس</a>
        <a href="{rel}videos/">الحلقات</a>
        <a href="{rel}mawdoo3/">المقالات</a>
        <a href="{rel}links/">كل الروابط</a>
        <a href="{rel}about">عن الأكاديمية</a>
        <a href="{rel}contact">تواصل</a>
        <a href="{rel}privacy">سياسة الخصوصية</a>
        <a href="{rel}terms">شروط الاستخدام</a>
      </div>
      <div class="foot-links foot-social">{sections.footer_links(esc)}</div>
    </div>
    <div class="copy">جميع النصوص الشرعية في الموقع منسوبة إلى مصادرها. © {SITE['name']}</div>
  </div>
</footer>
{RICH_JS}
{MOTION_JS}
{extra_js}</body>
</html>
"""

def _clean_hrefs(html):
    def fix(m):
        u = m.group(1)
        if u.startswith(("http://", "https://", "mailto:", "#")):
            return m.group(0)
        if u.endswith("index.html"):
            u = u[: -len("index.html")]
        elif u.endswith(".html"):
            u = u[: -len(".html")]
        return 'href="%s"' % (u or "./")
    return re.sub(r'href="([^"]+)"', fix, html)


def write(path, html):
    p = PUB / path
    p.parent.mkdir(parents=True, exist_ok=True)
    loc = path[:-len("index.html")] if path.endswith("index.html") else (path[:-len(".html")] if path.endswith(".html") else path)
    url = f"{BASE_URL}/{loc}"
    html = _clean_hrefs(html)
    html = html.replace('rel="noopener"', 'rel="noopener noreferrer"')
    if 'rel="canonical"' not in html and "</head>" in html:
        html = html.replace("</head>",
            f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n</head>', 1)
    p.write_text(html, encoding="utf-8")

# ---------- المتون ----------
# مصدر الحقيقة الوحيد للمتون: data/mutoon.json كما ورد من الأكاديمية.
# النصوص تُعرض حرفية كما في الملف، بلا أي تعديل. status: ready = يُنشر، soon = «قريبًا».
MUTOON_FILE = DATA / "mutoon.json"
MUTOON = json.loads(MUTOON_FILE.read_text(encoding="utf-8"))["mutoon"]


def load_matns():
    out = {}
    for m in MUTOON:
        d = dict(m)
        meta = MATNS.get(m["slug"], {})
        if meta.get("about"):
            d["about"] = meta["about"]
        d["field"] = m.get("category") or meta.get("field") or ""
        out[m["slug"]] = d
    return out


MATNS_DATA = load_matns()

# متون تُعرض كصفحات مصورة (data/matn-pages.json + الصور في data/matn-pages/<dir>/)
QURAN_PAGES_FILE = DATA / "quran-pages.json"
QURAN_PAGES = json.loads(QURAN_PAGES_FILE.read_text(encoding="utf-8")) if QURAN_PAGES_FILE.exists() else {}

PAGES_FILE = DATA / "matn-pages.json"
PAGES = json.loads(PAGES_FILE.read_text(encoding="utf-8")) if PAGES_FILE.exists() else {}

# أسماء عرض يحددها صاحب المكتبة (لا تغيير في النص نفسه)
DISPLAY_NAMES = {"lamiyyat-ibn-taymiyyah": "اللامية المنسوبة إلى ابن تيمية"}
for _slug, _nm in DISPLAY_NAMES.items():
    if _slug in MATNS_DATA:
        MATNS_DATA[_slug]["short"] = _nm
        MATNS_DATA[_slug]["title"] = _nm
MUTOON_READY = [m for m in MUTOON if m.get("status") == "ready" and (m.get("bayts") or m.get("items"))]
MUTOON_SOON = [m for m in MUTOON if m not in MUTOON_READY]

def pdf_manifest():
    f = ROOT / "pdf_manifest.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}

PDFS = pdf_manifest()

def download_block(slug):
    pdf = PDFS.get(slug)
    if pdf:
        meta = []
        if pdf.get("pages"): meta.append(f'{to_ar(pdf["pages"])} صفحة')
        meta.append(pdf.get("size", ""))
        main = (f'<a href="../downloads/{pdf["file"]}" download>⬇ تحميل المتن PDF'
                f'<span class="sz">{" · ".join(m for m in meta if m)}</span></a>')
    else:
        main = '<a class="dis" href="#" aria-disabled="true">⬇ تحميل المتن PDF<span class="sz">قريبًا</span></a>'
    n = len(SHARH.get(slug, []))
    sharh = (f'<a href="#sharh">📘 الشروح المتاحة</a>'
             if n else '<a class="dis" href="#" aria-disabled="true">📘 تنزيل الشرح<span class="sz">قريبًا</span></a>')
    return (f'<div class="dl">{main}{sharh}</div>'
            '<p class="src" style="border:0;padding:0;margin:0 0 8px">'
            'ملف المتن من إعداد الأكاديمية من نص المتن نفسه. ولا تُستضاف شروح عليها حقوق ناشر.</p>')

def matn_cards(rel=""):
    # قائمة المكتبة = متون الملف + المتون المصورة اللي مش في الملف
    items = list(MUTOON)
    have = {m["slug"] for m in MUTOON}
    for slug, cfg in PAGES.items():
        if slug in have:
            continue
        items.append({"slug": slug, "short": cfg.get("short") or cfg["title"],
                      "title": cfg["title"], "author": cfg.get("author", ""),
                      "category": cfg.get("category") or "متون", "status": "pages"})
    cats = []
    for m in items:
        c = m.get("category") or "متون"
        if c not in cats:
            cats.append(c)
    blocks = []
    for cat in cats:
        cells = []
        for m in [x for x in items if (x.get("category") or "متون") == cat]:
            src = MATNS_DATA.get(m["slug"], m)
            name = esc(src.get("short") or src.get("title") or m["slug"])
            author = esc(m.get("author") or "")
            if m.get("status") == "ready" and (m.get("bayts") or m.get("items")):
                cells.append(f'<a class="mitem" href="{rel}{m["slug"]}">'
                             f'<span class="nm">{name} <span class="tag">متاح</span></span>'
                             f'<span class="au">{author}</span></a>')
            elif m["slug"] in PAGES:
                cells.append(f'<a class="mitem" href="{rel}{m["slug"]}">'
                             f'<span class="nm">{name} <span class="tag">صفحات</span></span>'
                             f'<span class="au">{author}</span></a>')
            elif m.get("status") == "ready" and (m.get("bayts") or m.get("items")):
                cells.append(f'<a class="mitem" href="{rel}{m["slug"]}">'
                             f'<span class="nm">{name} <span class="tag">متاح</span></span>'
                             f'<span class="au">{author}</span></a>')
            else:
                cells.append(f'<div class="mitem soon"><span class="nm">{name} '
                             f'<span class="tag soon">قريبًا</span></span><span class="au">{author}</span></div>')
        blocks.append(f'<div class="cat"><h3>{esc(cat)}</h3><div class="mgrid">{"".join(cells)}</div></div>')
    return "".join(blocks)

MATN_NAMES = dict((m["slug"], m.get("short") or m.get("title") or m["slug"]) for m in MUTOON)


def lesson_sizes():
    """أحجام ملفات الدروس من مجلد public/durus (pdf/pptx لكل درس)."""
    out = {}
    for n in range(1, 11):
        e = {}
        for ext in ("pdf", "pptx"):
            f = PUB / "durus" / f"lesson-{n:02d}.{ext}"
            if f.exists():
                e[ext] = f.stat().st_size
        if e:
            out[n] = e
    return out


def books_body():
    return (f'<div class="phead"><div class="wrap">'
            f'<span class="kicker">المكتبة الكلاسيكية</span><h1>الكتب</h1>'
            f'<p class="lede">متون التجويد والحديث والنحو والعقيدة والسيرة التي تُدرَّس في الأكاديمية، '
            f'ومعها الشروح المتاحة لكل متن.</p></div></div>'
            f'<div class="wrap" style="padding:34px 0 10px">{matn_cards(rel="../mutoon/")}{sharh_library()}'
            f'<div class="note">المتون المعلَّمة بـ«قريبًا» لم يُضف نصها بعد، وتُضاف بنصوصها المعتمدة.</div>'
            f'</div>')


def sharh_row(r, rel=""):
    meta = [esc(r["author"])]
    if r.get("edition"):
        meta.append(esc(r["edition"]))
    if r.get("pages"):
        meta.append(f'{to_ar(r["pages"])} صفحة')
    if r.get("size"):
        meta.append(esc(r["size"]))
    if r.get("file"):
        btn = f'<a class="btn gold small" href="{rel}sharh/{r["slug"]}.html">افتح الشرح</a>'
    else:
        btn = '<span class="tag soon">قريبًا</span>'
    return (f'<div class="shrow"><div><div class="shname">{esc(r["name"])}</div>'
            f'<div class="shmeta">{" · ".join(meta)}</div></div>{btn}</div>')


def sharh_library():
    blocks = []
    for slug, rows in SHARH.items():
        if not rows:
            continue
        cells = "".join(sharh_row(r) for r in rows)
        blocks.append(f'<div class="cat"><h3>شروح {esc(MATN_NAMES.get(slug, slug))}</h3>'
                      f'<div class="shlist">{cells}</div></div>')
    return "".join(blocks)


def license_line(r):
    if not r.get("license"):
        return ""
    d = r.get("license_date")
    tail = f' — نُشرت على الأرشيف في {esc(d)}' if d else ""
    return (f'<p class="sub" style="margin-top:12px">النسخة منشورة برخصة {esc(r["license"])}{tail}، '
            f'فلا قيد على إعادة توزيعها.</p>')


def sharh_page(r, matn_name):
    dl = (f'<a class="btn gold" href="../../downloads/sharh/{r["file"]}" download '
          f'target="_blank" rel="noopener">تحميل الشرح (PDF)</a>')
    return (f'<div class="phead"><div class="wrap">'
            f'<span class="kicker">شروح المتون</span><h1>{esc(r["name"])}</h1>'
            f'<p class="lede">{esc(r["desc"])}</p></div></div>'
            f'<div class="wrap" style="padding:34px 0 var(--s5)">'
            f'<div class="shpage">'
            f'<div class="shfacts"><div><span>الشارح</span><strong>{esc(r["author"])}</strong></div>'
            f'<div><span>الطبعة</span><strong>{esc(r.get("edition","—"))}</strong></div>'
            f'<div><span>عدد الصفحات</span><strong>{to_ar(r["pages"]) if r.get("pages") else "—"}</strong></div>'
            f'<div><span>حجم الملف</span><strong>{esc(r.get("size","—"))}</strong></div>'
            f'<div><span>المتن</span><strong>{esc(matn_name)}</strong></div></div>'
            f'{license_line(r)}'
            f'<p class="sub">ملف مصور كامل، يُفتح في تاب جديد ويُحمّل على جهازك.</p>'
            f'<p style="margin:18px 0 0">{dl}</p>'
            f'<p style="margin:18px 0 0"><a class="btn ghost" href="../">رجوع إلى الكتب</a></p>'
            f'</div></div>')


def sharh_section(slug):
    rows = SHARH.get(slug) or []
    if not rows:
        return ""
    out = ['<div id="sharh" style="margin:26px 0 10px"><h2 style="font-size:20px;margin:0 0 4px">شروح المتن <span class="tag">'
           + to_ar(len(rows)) + ' شروح</span></h2>'
           '<p class="sub" style="margin:0 0 12px">الشروح المتاحة تُقرأ وتُحمّل من صفحاتها في الموقع.</p>'
           '<div class="shlist">']
    for r in rows:
        out.append(sharh_row(r, rel="../books/"))
    out.append('</div></div>')
    return "".join(out)


PAGER_JS = """
<script>
(function(){
  var figs=[].slice.call(document.querySelectorAll('.pg'));
  var lbl=document.getElementById('pc');
  if(!figs.length||!lbl) return;
  function ar(n){return String(n).replace(/[0-9]/g,function(d){return '٠١٢٣٤٥٦٧٨٩'[+d];});}
  var i=0;
  function upd(){lbl.textContent=ar(i+1)+' / '+ar(figs.length);}
  function go(n){
    i=Math.max(0,Math.min(figs.length-1,n));
    figs[i].scrollIntoView({behavior:'smooth',block:'start'});
    upd();
  }
  document.getElementById('pv').addEventListener('click',function(){go(i-1);});
  document.getElementById('nx').addEventListener('click',function(){go(i+1);});
  window.addEventListener('scroll',function(){
    var best=0,bd=1e9;
    for(var k=0;k<figs.length;k++){
      var d=Math.abs(figs[k].getBoundingClientRect().top-70);
      if(d<bd){bd=d;best=k;}
    }
    if(best!==i){i=best;upd();}
  },{passive:true});
  upd();
})();
</script>
"""


def quran_pages_links():
    if not QURAN_PAGES:
        return ""
    items = "".join(
        f'<a class="rpill" href="{rw}-pages">{esc(cfg.get("riwayah") or cfg["short"])} — نسخة مصورة</a>'
        for rw, cfg in QURAN_PAGES.items())
    return items


def prov_head(cfg):
    """بيانات الناشر والمصدر في رأس الصفحة (مش ظاهرة للزائر)."""
    if not (cfg.get("publisher") or cfg.get("source")):
        return ""
    ld = {"@context": "https://schema.org", "@type": "Book",
          "name": cfg["title"], "inLanguage": "ar", "numberOfPages": cfg["count"]}
    if cfg.get("publisher"):
        ld["publisher"] = {"@type": "Organization", "name": cfg["publisher"]}
    if cfg.get("source"):
        ld["isBasedOn"] = cfg["source"]
    return (f'<meta name="dcterms.publisher" content="{esc(cfg.get("publisher",""))}">'
            f'<meta name="dcterms.source" content="{esc(cfg.get("source",""))}">'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>')


def pages_viewer(slug, cfg, path=None, img_prefix="../../matn-pages",
                 back_href="../mutoon/", back_label="المتون"):
    imgs = []
    for n in range(1, cfg["count"] + 1):
        src = f'{img_prefix}/{cfg["dir"]}/' + (cfg["pattern"] % n)
        imgs.append(f'<figure class="pg"><img loading="lazy" decoding="async" src="{src}" '
                    f'alt="صفحة {to_ar(n)} من {esc(cfg["short"])}"><figcaption>{to_ar(n)}</figcaption></figure>')
    out = path or f'mutoon/{slug}.html'
    ready_text = slug in {m["slug"] for m in MUTOON_READY}
    crumbs = f'<a href="{back_href}">{back_label}</a>'
    if ready_text and back_href == "../mutoon/":
        crumbs = f'<a href="{slug}">نص المتن</a> / ' + crumbs
    body = (f'<div class="phead"><div class="wrap">'
            f'<span class="kicker">{esc(cfg.get("kicker", "متن مصور"))}</span><h1>{esc(cfg["title"])}</h1>'
            f'<p class="lede">{esc(cfg.get("note",""))}</p></div></div>'
            f'<div class="wrap" style="padding:20px 0 var(--s5)">'
            f'<div class="crumbs" style="margin-bottom:10px">{crumbs} ← {esc(cfg["short"])}</div>'
            f'<div class="pgbar"><button class="btn ghost small" id="pv" type="button">السابق</button>'
            f'<span id="pc" class="pgcount"></span>'
            f'<button class="btn ghost small" id="nx" type="button">التالي</button></div>'
            f'<div class="pgview">{"".join(imgs)}</div></div>')
    active = "quran/" if out.startswith("quran/") else "mutoon/"
    prov = prov_head(cfg)
    write(out, page(f'{cfg["short"]} — {SITE["name"]}', body, active=active,
          desc=f'{cfg["title"]} — {cfg["count"]} صفحة مصورة تُقرأ صفحة صفحة.',
          rel="../", extra_head=prov, extra_js=PAGER_JS, rich=True, bodycls="inner"))


def about_block(d):
    if not d.get("about"):
        return ""  # مفيش نبذة مسجلة: ما نعرضش صندوق فاضي
    paras = "".join(f"<p>{p}</p>" for p in d.get("about", []))
    src = ""  # المصادر محفوظة في البيانات للتوثيق الداخلي فقط، ولا تُعرض للزائر
    return (f'<details class="about" open><summary>عن المتن والناظم</summary>'
            f'<div class="about-body">{paras}{src}</div></details>')


ACCT_JS = """
<script>
(function(){
  var a=document.getElementById("acctBtn"); if(!a) return;
  var lg=a.querySelector(".acct-lg"), sm=a.querySelector(".acct-sm");
  function set(t){ if(lg) lg.textContent=t; if(sm) sm.textContent=t; }
  var t=""; try{ t=localStorage.getItem("mtk")||""; }catch(e){}
  if(!t) return;
  set("حسابي"); a.className += " on";
  var last=0; try{ last=+(sessionStorage.getItem("mtkok")||0); }catch(e){}
  if(Date.now()-last < 600000) return;
  try{
    fetch("https://almustanir-api.mostanir.workers.dev/api/me", { headers: { authorization: "Bearer "+t } })
      .then(function(r){
        if(r.status===401){ try{ localStorage.removeItem("mtk"); sessionStorage.removeItem("mtkok"); }catch(e){} set("تسجيل الدخول"); a.className=a.className.replace(" on",""); }
        else if(r.ok){ try{ sessionStorage.setItem("mtkok", String(Date.now())); }catch(e){} }
      })
      .catch(function(){});
  }catch(e){}
})();
</script>
"""

MOTION_JS = """
<script>
(function(){
  var d=document.documentElement;
  var rm=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)');
  var gentle=!!(rm&&rm.matches);
  var sel='.acc,.sect-head,.contact-ch,.steps>li,.ab-hero,.ab-media,.ab-copy>*,.ab-grid>.card,.brow,.lrow,.vcard';
  var els=[].slice.call(document.querySelectorAll(sel));
  if(!('IntersectionObserver' in window)) return;
  els.forEach(function(el,i){
    var p=el.parentElement, sibs=p?[].slice.call(p.children).filter(function(c){return c.matches(sel);}):[];
    var k=sibs.indexOf(el); if(k<0)k=0;
    el.style.transitionDelay=Math.min(k*(gentle?35:70),gentle?140:260)+'ms';
    el.classList.add('reveal');
  });
  var io=new IntersectionObserver(function(entries){
    entries.forEach(function(en){
      if(en.isIntersecting){ en.target.classList.add('in'); io.unobserve(en.target); }
    });
  },{rootMargin:'0px 0px -8% 0px',threshold:0.06});
  els.forEach(function(el){ io.observe(el); });
  // أمان: أي عنصر لسه مخفي بعد ١.٢ ثانية يظهر، حتى لو المراقب ما اشتغلش
  setTimeout(function(){ els.forEach(function(el){ el.classList.add('in'); }); },1200);
  window.addEventListener('load',function(){
    setTimeout(function(){ els.forEach(function(el){ el.classList.add('in'); }); },700);
  });
  // fade between pages
  document.addEventListener('click',function(e){
    if(e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey) return;
    var a=e.target.closest?e.target.closest('a'):null;
    if(!a) return;
    var href=a.getAttribute('href')||'';
    if(!href||href.charAt(0)==='#'||a.target||a.hasAttribute('download')) return;
    if(a.host!==location.host) return;
    if(/^(mailto:|tel:|https?:\/\/(?!almustanir-academy-cdd))/i.test(href)) return;
    e.preventDefault();
    d.classList.add('leaving');
    setTimeout(function(){ location.href=a.href; },110);
  });
  window.addEventListener('pageshow',function(){ d.classList.remove('leaving'); });
})();
</script>
<script>
/* ===== حركة السكرول: هيدر + شريط تقدم + بارالاكس + عدّادات (transform/opacity فقط) ===== */
(function(){
  var d=document.documentElement;
  var mq=window.matchMedia?window.matchMedia.bind(window):null;
  var rmq=mq&&mq('(prefers-reduced-motion: reduce)');
  var reduce=!!(rmq&&rmq.matches);
  var hd=document.querySelector('header.site');
  var navt=document.getElementById('navt');

  var prog=null;
  if(!reduce && !document.getElementById('prog')){
    prog=document.createElement('div');
    prog.className='hdprog';
    prog.setAttribute('aria-hidden','true');
    document.body.appendChild(prog);
  }

  var plx=[].slice.call(document.querySelectorAll('.ab-media img,.ab-hero img'));
  var heroEl=document.querySelector('.hero-emblem');
  var heroSec=document.querySelector('.hhero,.phead');
  var gk=reduce?0.5:1;
  function plxFrame(){
    var vh=window.innerHeight, y=window.pageYOffset||d.scrollTop||0;
    for(var i=0;i<plx.length;i++){
      var el=plx[i], r=el.getBoundingClientRect();
      if(r.bottom<-60||r.top>vh+60){ continue; }
      var c=((r.top+r.height/2)-vh/2)/vh;
      var k=parseFloat(el.getAttribute('data-plx'))||36;
      var ty=Math.max(-k,Math.min(k,-c*k*1.9))*gk;
      if(!el.classList.contains('plx')) el.classList.add('plx');
      el.style.transform='translate3d(0,'+ty.toFixed(1)+'px,0) scale('+(1+Math.abs(c)*0.05).toFixed(3)+')';
    }
    if(heroEl&&heroSec){
      var hh=heroSec.offsetHeight||1;
      if(y<hh*1.6){
        var p=Math.min(1,Math.max(0,y/hh));
        heroEl.style.transform='translate3d(0,'+(-p*80*gk).toFixed(1)+'px,0) scale('+(1+p*0.14*gk).toFixed(3)+')';
      }
    }
  }

  var lastY=window.pageYOffset||0, upAcc=0, downAcc=0, ticking=false, PIN=680;
  function frame(){
    ticking=false;
    var y=window.pageYOffset||d.scrollTop||0;
    var h=d.scrollHeight-window.innerHeight;
    if(hd){
      d.classList.toggle('hd', y>20);
      var dy=y-lastY;
      if(dy>0){ downAcc+=dy; upAcc=0; } else if(dy<0){ upAcc-=dy; downAcc=0; }
      var busy=!!(navt&&navt.checked)||hd.contains(document.activeElement);
      if(y>PIN){
        d.classList.add('hd-sticky');
        if(busy||upAcc>50){ d.classList.add('hd-show'); }
        else if(downAcc>60){ d.classList.remove('hd-show'); }
      } else {
        d.classList.remove('hd-sticky');
        d.classList.remove('hd-show');
      }
    }
    if(prog){
      var p=h>0?Math.min(1,Math.max(0,y/h)):0;
      prog.style.transform='scaleX('+p.toFixed(4)+')';
    }
    if(plxFrame) plxFrame();
    lastY=y;
  }
  function onScroll(){ if(!ticking){ ticking=true; requestAnimationFrame(frame); } }
  window.addEventListener('scroll',onScroll,{passive:true});
  window.addEventListener('resize',onScroll,{passive:true});
  frame();

  /* خطوط الفواصل بتترسم مع النزول */
  var orns=[].slice.call(document.querySelectorAll('.orn'));
  if(orns.length&&'IntersectionObserver' in window){
    var io2=new IntersectionObserver(function(es){
      es.forEach(function(en){ if(en.isIntersecting){ en.target.classList.add('on'); io2.unobserve(en.target); } });
    },{threshold:.4});
    orns.forEach(function(o){ io2.observe(o); });
    setTimeout(function(){ orns.forEach(function(o){ o.classList.add('on'); }); },1600);
  }

  /* عدّاد الأرقام: لو جي إس إيه بّي مش موجود أو الحركة متقّلة، الأرقام تتحسب هنا */
  var cnts=[].slice.call(document.querySelectorAll('[data-count]'));
  if(cnts.length){
    var ar='٠١٢٣٤٥٦٧٨٩';
    var arN=function(n){return String(n).replace(/\d/g,function(c){return ar[+c];});};
    var done=function(el){ el.textContent=arN(parseInt(el.getAttribute('data-count'),10)||0); };
    if(reduce||window.gsap||!('IntersectionObserver' in window)){
      if(reduce||!('IntersectionObserver' in window)) cnts.forEach(done);
    } else {
      var io=new IntersectionObserver(function(es){
        es.forEach(function(en){
          if(!en.isIntersecting) return;
          var el=en.target, t=parseInt(el.getAttribute('data-count'),10)||0, st=null;
          io.unobserve(el);
          requestAnimationFrame(function step(ts){
            if(st===null) st=ts;
            var p=Math.min(1,(ts-st)/1300);
            el.textContent=arN(Math.round(t*(1-Math.pow(1-p,3))));
            if(p<1) requestAnimationFrame(step);
          });
        });
      },{threshold:.35});
      cnts.forEach(function(c){ io.observe(c); });
    }
  }
})();
</script>
"""

SEARCH_JS = """
<script>
(function(){
  var input=document.getElementById('q'); if(!input) return;
  var count=document.getElementById('cnt');
  function norm(s){
    return (s||'').replace(/[\\u0610-\\u061A\\u064B-\\u065F\\u0670\\u06D6-\\u06ED\\u0640]/g,'')
      .replace(/[\\u0623\\u0625\\u0622\\u0671]/g,'\\u0627').replace(/\\u0649/g,'\\u064A')
      .replace(/\\u0629/g,'\\u0647').replace(/\\s+/g,' ').trim();
  }
  var bayts=[].slice.call(document.querySelectorAll('.bayt, .nthr'));
  var secs=[].slice.call(document.querySelectorAll('.sec-title'));
  bayts.forEach(function(b){ b.dataset.n=norm(b.textContent); });
  input.addEventListener('input',function(){
    var q=norm(input.value); var shown=0;
    bayts.forEach(function(b){
      var ok=!q||b.dataset.n.indexOf(q)>-1;
      b.classList.toggle('hide',!ok); if(ok) shown++;
    });
    secs.forEach(function(s){
      var any=false,n=s.nextElementSibling;
      while(n&&!n.classList.contains('sec-title')){
        if(n.classList.contains('bayt')&&!n.classList.contains('hide')) any=true;
        n=n.nextElementSibling;
      }
      s.style.display=(q&&!any)?'none':'';
    });
    if(count) count.textContent= q? (shown+' نتيجة') : '';
  });
})();
</script>
"""

def source_block(d):
    out = []
    if d.get("source"):
        out.append(f'<div class="note src-note"><b>المصدر:</b> {esc(d["source"])}</div>')
    if d.get("notes_text"):
        _lines = "".join(f"<div>{esc(x)}</div>" if x.strip() else "<div>&nbsp;</div>"
                         for x in d["notes_text"].split("\n"))
        out.append('<details class="var-note"><summary>ملاحظات على النص</summary>'
                   f'<div class="notes-body">{_lines}</div></details>')
    vs = d.get("variants") or []
    if vs:
        rows = "".join(f'<li><b>البيت {to_ar(v["n"])}:</b> {esc(v["alt"])}</li>' for v in vs)
        intro = (f'<p class="var-intro">{esc(d["variants_intro"])}</p>'
                 if d.get("variants_intro") else "")
        _n = len(vs)
        _lbl = ("في موضع واحد" if _n == 1 else
                "في موضعين" if _n == 2 else
                f"في {to_ar(_n)} مواضع" if _n <= 10 else
                f"في {to_ar(_n)} موضعًا")
        out.append(f'<details class="var-note"><summary>اختلاف النسخ {_lbl}'
                   f'</summary>{intro}<ul>{rows}</ul></details>')
    return "".join(out)

def matn_page(slug, d):
    title = d.get("title") or slug
    short = d.get("short") or title
    bayts = d.get("bayts") or []
    sections = d.get("sections") or []
    items = d.get("items") or []
    meta = [f'<span class="chip">{d.get("author","")}</span>'] if d.get("author") else []
    if d.get("field"): meta.append(f'<span class="chip">{d["field"]}</span>')
    UNIT_WORD = {"بيت": "بيتًا", "حديث": "حديثًا", "باب": "بابًا", "فصل": "فصلًا",
                 "أصل": "أصلًا", "مقطع": "مقطعًا", "فقرة": "فقرة"}
    is_nazm = bool(bayts)
    unit = d.get("unit") or ("بيت" if is_nazm else ("حديث" if d.get("format") == "hadith" else "باب"))
    meta.append(f'<span class="chip">{"نظم" if is_nazm else "متن نثري"}</span>')
    n_units = d.get("item_count") or len(bayts or items)
    if n_units:
        meta.append(f'<span class="chip">{to_ar(n_units)} {UNIT_WORD.get(unit, unit)}</span>')
    body = [f'<div class="wrap"><div class="crumbs"><a href="../mutoon/">المتون</a> ← {esc(short)}</div>',
            f'<div class="matn-head"><h1>{esc(title)}</h1><div class="meta">{"".join(meta)}</div></div>'
            + ((f'<p style="margin:10px 0 0"><a class="btn ghost small" href="{slug}-pages">'
                f'نسخة مصورة: {to_ar(PAGES[slug]["count"])} صفحة</a></p>') if slug in PAGES else ""),
            about_block(d), download_block(slug), source_block(d), sharh_section(slug)]
    if bayts or items:
        _u = d.get("unit") or ("حديث" if d.get("format") == "hadith" else "باب")
        _lbl = {"حديث": "الأحاديث", "باب": "الأبواب", "فصل": "الفصول",
                "أصل": "الأصول", "مقطع": "المقاطع"}.get(_u, "النص")
        ph = ("ابحث في الأبيات (بدون تشكيل)…" if bayts else "ابحث في " + _lbl + " (بدون تشكيل)…")
        body.append(f'<div class="searchbar"><div class="row"><input id="q" type="search" '
                    f'placeholder="{ph}" aria-label="بحث في النص">'
                    '<span class="count" id="cnt"></span></div></div>')
        by_n = {x["n"]: x for x in (bayts or items)}
        # متون من غير أبواب: تُعرض كلها في قائمة واحدة
        secs = sections or ([{"title": "", "from": min(by_n), "to": max(by_n)}] if by_n else [])
        for sec in secs:
            if sec.get("title"):
                body.append(f'<div class="sec-title">{esc(sec["title"])}</div>')
            for n in range(sec["from"], sec["to"] + 1):
                b = by_n.get(n)
                if not b: continue
                if "text" in b:
                    inner = ""
                    if b.get("title"):
                        inner += f'<span class="ititle" style="display:block;font-weight:700;margin-bottom:6px">{esc(b["title"])}</span>'
                    _paras = [x.strip() for x in b["text"].split("\n\n") if x.strip()]
                    inner += "".join(f'<p class="nthr-p">{esc(x)}</p>' for x in _paras)
                    if b.get("takhrij"):
                        inner += (f'<span class="takhrij" style="display:block;margin-top:8px;'
                                  f'font-size:.86em;opacity:.8">{esc(b["takhrij"])}</span>')
                    if b.get("zawaid"):
                        inner += ('<span class="tag" style="display:inline-block;margin-top:8px;'
                                  'font-size:.78em">من زيادة ابن رجب</span>')
                    body.append(f'<div class="nthr"><div class="num">{to_ar(n)}</div>'
                                f'<div class="txt">{inner}</div></div>')
                else:
                    body.append(f'<div class="bayt"><div class="num">{to_ar(n)}</div><div class="txt">'
                                f'<span class="hemi">{esc(b["a"])}</span>'
                                f'<span class="hemi">{esc(b["b"])}</span></div></div>')
    else:
        body.append('<div class="note" style="margin-top:10px">نص المتن قيد الإضافة. '
                    'النبذة أعلاه جاهزة، وسيُضاف النص مرقّمًا مع البحث فور اعتماده.</div>')
    body.append('</div>')
    write(f"mutoon/{slug}.html", page(f"{short} — {SITE['name']}", "".join(body),
          active="mutoon/", desc=f"{title} — نبذة عن المتن والناظم، " + ("والأبيات مرقّمة." if bayts else "ونصّه مقسّم على أبوابه."),
          rel="../", extra_js=SEARCH_JS, rich=True))

# ---------- المواضيع ----------
def article_page(a):
    body = [f'<div class="wrap prose"><div class="crumbs" style="margin-bottom:10px">'
            f'<a href="../mawdoo3/">المواضيع</a> ← {esc(a["title"])}</div>',
            f'<h1>{esc(a["title"])}</h1>']
    for p in a.get("lead", []):
        body.append(f"<p>{p}</p>")
    if a.get("parts"):
        d = MATNS_DATA[a["matn"]]
        by_n = {b["n"]: b for b in d.get("bayts", [])}
        for name, frm, to, note in a["parts"]:
            body.append(f"<h2>{esc(name)}</h2><p>{note}</p>")
            for n in range(frm, to + 1):
                b = by_n.get(n)
                if not b: continue
                body.append(f'<div class="quote">{esc(b["a"])}<br>{esc(b["b"])}'
                            f'<span class="ref">تحفة الأطفال — البيت {to_ar(n)}</span></div>')
    for head, paras in a.get("prose", []):
        body.append(f"<h2>{esc(head)}</h2>")
        for p in paras:
            body.append(f"<p>{p}</p>")
    if a.get("matn"):
        short = MATNS_DATA[a["matn"]].get("short") or MATNS_DATA[a["matn"]].get("title")
        body.append(f'<p style="margin-top:26px"><a class="btn ghost" href="../mutoon/{a["matn"]}">'
                    f'اقرأ المتن كاملًا: {esc(short)}</a></p>')
    body.append('</div>')
    write(f"mawdoo3/{a['slug']}.html", page(f"{a['title']} — {SITE['name']}", "".join(body),
          active="mawdoo3/", desc=a["excerpt"], rel="../", rich=True))

def main():
    if PUB.exists():
        for p in PUB.iterdir():
            if p.name not in ("assets", "downloads"):
                shutil.rmtree(p) if p.is_dir() else p.unlink()
    (PUB / "assets").mkdir(parents=True, exist_ok=True)
    for f in ("logo.png", "brand.jpg", "about-card.png", "og.jpg"):
        shutil.copy(DATA / f, PUB / "assets" / f)

    # ملفات دروس الدورة (PDF + PowerPoint) تتنسخ لكل بناء
    if (DATA / "durus").exists():
        (PUB / "durus").mkdir(parents=True, exist_ok=True)
        for f in (DATA / "durus").iterdir():
            if f.is_file():
                shutil.copy(f, PUB / "durus" / f.name)

    # الرئيسية
    hero = f"""<div class="hhero">
      <div class="hglow"></div>
      <div class="wrap hgrid2">
        <div class="hero-copy">
          <span class="kicker">متون · دروس · سبورة · حلقات</span>
          <h1>{SITE['full']}</h1>
          <p class="lede">منصة تعليمية تجمع حفظ كتاب الله إلى دراسة المتون العلمية، على ترتيب يبدأ من أول متن وينتهي بإتمامه. تُعرض المتون بنصوصها المرقّمة، ومع كل متن نبذة عن ناظمه وشروحه المعتمدة، ليعرف الطالب ما يقرأ ولماذا يقرأه. ومع الحفظ دروس ودورات مختصرة تشرح المسائل قبل حفظها، وسبورة تفاعلية للحصص المباشرة، وحلقات مرئية تُنشر على قناة الأكاديمية.</p>
          <div class="hero-actions hero-tabs" id="heroTabs">
            <a class="btn gold tab-btn is-on" href="mutoon/">تصفّح المتون</a>
            <a class="btn ghost tab-btn" href="durus/">الدروس والدورات</a>
            <span class="tab-ind" aria-hidden="true"></span>
          </div>
        </div>
        <div class="hero-emblem">
          {rosette()}
          <span class="logo-badge"><img src="assets/logo.png" alt="شعار أكاديمية المستنير لتحفيظ القرآن الكريم" width="256" height="256"><i class="shine" aria-hidden="true"></i></span>
        </div>
      </div>
      <div class="hscroll">اسحب للأسفل <span></span></div>
    </div>"""
    cards = f"""<section class="block"><div class="wrap">
      <div class="sect-head">{rosette("rosette-sm")}<h2>أقسام الموقع</h2></div>
      <p class="sub">كل ما تقدمه الأكاديمية في مكان واحد.</p>
      <div class="cards">
        <a class="card" href="mutoon/"><h3>المتون العلمية</h3>
          <p>متون التجويد والحديث والنحو والعقيدة، بنصوصها مرقّمة، مع نبذة عن كل متن وناظمه وشروحه.</p>
          <span class="more">افتح المكتبة ←</span></a>
        <a class="card" href="durus/"><h3>الدروس والدورات</h3>
          <p>دورة المستنير في علم التجويد: عشرة دروس، من مقدمة العلم إلى دليل المعلمة.</p>
          <span class="more">الدروس ←</span></a>
        <a class="card" href="board/"><h3>سبورة المستنير</h3>
          <p>سبورة الحصص التفاعلية: عرض المتون، والشرح بالقلم والتمييز، ومشاركة الحصة.</p>
          <span class="more">السبورة ←</span></a>
        <a class="card" href="videos/"><h3>الحلقات</h3>
          <p>سلاسل الأكاديمية المرئية، ومنها «نبض الآية»، وقناة تليجرام.</p>
          <span class="more">الحلقات ←</span></a>
        <a class="card" href="games/"><h3>الاختبارات والألعاب</h3>
          <p>لعبة مخارج الحروف، وألعاب قصيرة تُثبّت ما في المتون.</p>
          <span class="more">العب ←</span></a>
        <a class="card" href="mawdoo3/"><h3>المقالات والمواضيع</h3>
          <p>دروس مبنية على نصوص المتون، ومقالات في طريقة الطلب والحفظ.</p>
          <span class="more">اقرأ ←</span></a>
        <a class="card" href="links/"><h3>روابط الأكاديمية</h3>
          <p>السبورة، وقناة تليجرام، والبوت — كلها في صفحة واحدة.</p>
          <span class="more">الروابط ←</span></a>
      </div>
    </div></section>"""
    feat = f"""<section class="block"><div class="wrap">
      <div class="sect-head">{rosette("rosette-sm")}<h2>من المكتبة</h2></div>
      <p class="sub">أول متن مكتمل في الموقع، وفيه واحد وستون بيتًا في تجويد القرآن.</p>
      <div class="cards">
        <a class="card" href="mutoon/tuhfat-al-atfal"><h3>تحفة الأطفال</h3>
          <p>منظومة الجمزوري في تجويد القرآن: النون الساكنة والتنوين، والميم الساكنة، ولام التعريف، والمتماثلين والمتقاربين، والمدود.</p>
          <span class="more">اقرأ المتن ←</span></a>
        <a class="card" href="mawdoo3/nun-sakinah-wa-tanween.html"><h3>درس: أحكام النون الساكنة والتنوين</h3>
          <p>الأحكام الأربعة وحروف كل حكم كما نظمها الجمزوري في أحد عشر بيتًا.</p>
          <span class="more">اقرأ الدرس ←</span></a>
      </div>
    </div></section>"""
    overcards = f"""<div class="wrap overcards">
      <a class="card" href="mutoon/"><h3>المتون العلمية</h3><p>متون التجويد والحديث والنحو والعقيدة، بنصوصها مرقّمة، مع نبذة عن كل متن وناظمه وشروحه.</p><span class="more">افتح المكتبة ←</span></a>
      <a class="card" href="durus/"><h3>الدروس والدورات</h3><p>دورة المستنير في علم التجويد: عشرة دروس، من مقدمة العلم إلى دليل المعلمة.</p><span class="more">الدروس ←</span></a>
      <a class="card" href="board/"><h3>سبورة المستنير</h3><p>سبورة الحصص التفاعلية: عرض المتون، والشرح بالقلم والتمييز، ومشاركة الحصة.</p><span class="more">السبورة ←</span></a>
    </div>"""
    darkband = f"""<section class="darkband"><div class="wrap dgrid">
      <div><h2>من المكتبة: تحفة الأطفال</h2>
        <p>منظومة الجمزوري في تجويد القرآن: النون الساكنة والتنوين، والميم الساكنة، ولام التعريف، والمتماثلين والمتقاربين، والمدود — بنصّها المرقّم ونبذة عن الناظم.</p>
        <div class="dstats"><div><b data-count="61">٦١</b><span>بيتًا مرقّمة</span></div><div><b data-count="3">٣</b><span>متون تجويد</span></div><div><b data-count="10">١٠</b><span>دروس</span></div></div>
        <p style="margin-top:22px"><a class="btn gold" href="mutoon/tuhfat-al-atfal">اقرأ المتن</a></p>
      </div>
      <img src="assets/about-card.png" alt="أكاديمية المستنير لتحفيظ القرآن الكريم">
    </div></section>"""
    pinsec = f"""<section class="pinsec"><div class="pinwrap">
      <div class="pinsticky">
        <div class="pinhead"><span class="kicker">كيف تدرس على المستنير</span><h2>ثلاث خطوات، من أول متن إلى إتمامه</h2></div>
        <div class="pinpanels">
          <article class="pinpanel on" data-i="0"><span class="pnum">١</span><h3>المتون العلمية</h3>
            <p>متون التجويد والحديث والنحو والعقيدة، بنصوصها مرقّمة، مع نبذة عن كل متن وناظمه وشروحه.</p>
            <a class="btn ghost" href="mutoon/">افتح المكتبة</a></article>
          <article class="pinpanel" data-i="1"><span class="pnum">٢</span><h3>الدروس والدورات</h3>
            <p>دورة المستنير في علم التجويد: عشرة دروس، من مقدمة العلم إلى دليل المعلمة.</p>
            <a class="btn ghost" href="durus/">الدروس</a></article>
          <article class="pinpanel" data-i="2"><span class="pnum">٣</span><h3>سبورة المستنير</h3>
            <p>سبورة الحصص التفاعلية: عرض المتون، والشرح بالقلم والتمييز، ومشاركة الحصة.</p>
            <a class="btn ghost" href="board/">السبورة</a></article>
        </div>
      </div>
    </div></section>"""
    write("index.html", page(f"{SITE['full']}", hero + overcards + divider() + cards + pinsec + darkband + divider() + feat, active="index.html", rich=True, bodycls="home"))

    # صفحة المتون
    mb = f"""<div class="phead"><div class="wrap">
        <span class="kicker">مكتبة المتون</span>
        <h1>المتون العلمية</h1>
        <p class="lede">مكتبة المتون مرتّبة على الفنون. المتن المتاح له صفحة فيها نبذة عن المتن والناظم، وأبياته مرقّمة على أبوابه، وبحث في الأبيات. وما عليه «قريبًا» يُضاف بنصه المعتمد.</p>
      </div></div>
      <div class="wrap" style="padding:34px 0 10px">
      {matn_cards()}
      <div class="note">المتون المعلَّمة بـ«قريبًا» لم يُضف نصها بعد. تُضاف بنصوصها المعتمدة، ولا يُعرض نص ناقص.</div>
      <div class="note" style="margin-top:8px">عدد المتون في المكتبة: {to_ar(len(MUTOON))} متنًا، المتاح منها الآن {to_ar(len(MUTOON_READY))}.</div>
    </div>"""
    write("mutoon/index.html", page(f"المتون العلمية — {SITE['name']}", mb, active="mutoon/",
          desc="مكتبة المتون العلمية: التجويد والحديث والنحو والعقيدة، بنصوصها المرقّمة.", rel="../", rich=True, bodycls="inner"))

    for m in MUTOON_READY:
        matn_page(m["slug"], MATNS_DATA[m["slug"]])

    # بيانات التجويد الملون (حفص)
    tj_src = DATA / "quran-tajweed"
    tj_dst = PUB / "assets" / "quran-tajweed"
    if tj_src.exists():
        if tj_dst.exists():
            shutil.rmtree(tj_dst)
        shutil.copytree(tj_src, tj_dst)

    # المتون المصورة: ننسخ الصفحات ونولّد عارض لكل متن
    if PAGES:
        src_pages = DATA / "matn-pages"
        dst_pages = PUB / "matn-pages"
        if dst_pages.exists():
            shutil.rmtree(dst_pages)
        dst_pages.mkdir(parents=True, exist_ok=True)
        for slug, cfg in PAGES.items():
            src_dir = src_pages / cfg["dir"]
            if not src_dir.exists():
                continue
            shutil.copytree(src_dir, dst_pages / cfg["dir"])
            ready_text = slug in {m["slug"] for m in MUTOON_READY}
            pages_viewer(slug, cfg, f'mutoon/{slug}-pages.html' if ready_text else None)

    # صفحات المصاحف المصورة (مصحف التجويد الملوّن)
    if QURAN_PAGES:
        qp_src = DATA / "matn-pages"
        qp_dst = PUB / "matn-pages"
        qp_dst.mkdir(parents=True, exist_ok=True)
        for rw, cfg in QURAN_PAGES.items():
            sd = qp_src / cfg["dir"]
            if sd.exists():
                dd = qp_dst / cfg["dir"]
                if dd.exists():
                    shutil.rmtree(dd)
                shutil.copytree(sd, dd)
            rows = json.loads((DATA / "quran-src-v10" / f"{rw}.json").read_text(encoding="utf-8"))
            surahs, juzs, payload = qpages.text_index(rw, rows)
            (PUB / "quran-text").mkdir(parents=True, exist_ok=True)
            (PUB / "quran-text" / f"{rw}.json").write_text(payload, encoding="utf-8")
            crumb = f'<a href="../quran/">المصحف</a> ← {esc(cfg["short"])}'
            qbody = (f'<div class="phead"><div class="wrap">'
                     f'<span class="kicker">{esc(cfg.get("kicker", "صفحات مصورة"))}</span>'
                     f'<h1>{esc(cfg["title"])}</h1>'
                     f'<p class="lede">{esc(cfg.get("note",""))}</p></div></div>'
                     f'<div class="wrap" style="padding:0 0 10px"><div class="crumbs">{crumb}</div></div>'
                     + qpages.body(rw, cfg, surahs, juzs))
            write(f'quran/{rw}-pages.html', page(
                f'{cfg["short"]} — {SITE["name"]}', qbody, active="quran/",
                desc=f'{cfg["title"]} — {cfg["count"]} صفحة مصورة، تنقّل بالسورة والجزء ورقم الصفحة، وبحث في نص الرواية.',
                rel="../", extra_head=prov_head(cfg) + qpages.CSS, extra_js=qpages.JS,
                rich=True, bodycls="inner"))

    # صفحة المصحف: عرض بصفحات المصحف، كل رواية بتقسيمها
    qb = """<div class="phead"><div class="wrap">
        <span class="kicker">نصوص المصحف برواياتها</span>
        <h1>المصحف</h1>
        <p class="lede">صفحات المصحف كاملة بأربع روايات: حفص وشعبة عن عاصم، وقالون وورش عن نافع. تقليب بالصفحة، وانتقال بالسورة والجزء، والصفحة بعرضها الكامل.</p>
      </div></div>
      <div class="wrap" style="padding:6px 0 40px">
      <div id="qread">
        <div class="qbar">
          <div class="rtabs" role="group" aria-label="اختيار الرواية">
            <button class="rpill on" type="button" data-r="hafs" aria-pressed="true">حفص عن عاصم</button>
            <button class="rpill" type="button" data-r="shouba" aria-pressed="false">شعبة عن عاصم</button>
            <button class="rpill" type="button" data-r="qaloon" aria-pressed="false">قالون عن نافع</button>
            <button class="rpill" type="button" data-r="warsh" aria-pressed="false">ورش عن نافع</button>
          </div>
          <div class="qnav">
            <select id="qsurah" aria-label="اختيار السورة"><option value="">جارٍ التحميل…</option></select>
            <select id="qjuz" aria-label="اختيار الجزء"><option value="1">الجزء ١</option></select>
            <label class="qjump">صفحة <input id="qpage" type="number" min="1" max="604" value="1" inputmode="numeric" aria-label="رقم الصفحة"></label>
            <button id="qtj" class="rpill" type="button" aria-pressed="false">تجويد ملوّن</button>
            {quran_pages_links()}
            <div class="qsize"><span class="lb">الحجم</span>
              <button id="qzin" type="button" aria-label="تكبير الخط">+</button>
              <button id="qzout" type="button" aria-label="تصغير الخط">−</button></div>
          </div>
        </div>
        <div class="qsheet">
          <div class="qhead" id="qhead"><span class="qsn">سورة الفاتحة</span><span class="qjz">الجزء ١</span></div>
          <div class="qframe">
            <div id="qbody" aria-busy="true"><span class="qload">جارٍ تحميل الصفحة…</span></div>
            <div class="qfoot" id="qfoot"></div>
          </div>
          <div class="qnav qnav-b">
            <button id="qprev" type="button">الصفحة السابقة</button>
            <button id="qnext" type="button">الصفحة التالية</button>
          </div>
        </div>
      </div>
      </div>"""
    qb = qb.replace("{quran_pages_links()}", quran_pages_links())
    write("quran/index.html", page(f"المصحف — {SITE['name']}", qb, active="quran/",
          desc="صفحات المصحف كاملة بروايات حفص وشعبة وقالون وورش، بتقسيم صفحات كل رواية.",
          rel="../", rich=True, bodycls="inner",
          extra_js='<script src="../assets/quran.js" defer></script>'))

    # المواضيع
    items = "".join(
        f'<a class="card" href="{a["slug"]}.html"><h3>{a["title"]}</h3><p>{a["excerpt"]}</p>'
        f'<span class="more">اقرأ ←</span></a>' for a in ARTICLES)
    write("mawdoo3/index.html", page(f"المواضيع والدروس — {SITE['name']}",
          f'<div class="wrap" style="padding:26px 0 10px"><h1>المواضيع والدروس</h1>'
          f'<p class="lede">دروس مبنية على نصوص المتون، ومقالات في طريقة الطلب والحفظ.</p>'
          f'<div class="cards">{items}</div></div>', active="mawdoo3/",
          desc="دروس ومقالات في التجويد وطريقة حفظ المتون.", rel="../", rich=True))
    for a in ARTICLES:
        article_page(a)

    # الأقسام الجديدة
    pages = [
        ("durus/index.html", "الدروس والدورات", sections.lessons_page(esc, to_ar, lesson_sizes()), "دروس",
         "دورة المستنير في علم التجويد: عشرة دروس كاملة."),
        ("board/index.html", "سبورة المستنير", sections.board_page(esc, SITE), "السبورة",
         "سبورة المستنير التفاعلية: عرض المتون والشرح المباشر."),
        ("videos/index.html", "الحلقات والفيديوهات", sections.videos_page(esc, to_ar), "الحلقات",
         "حلقات الأكاديمية ومنها سلسلة نبض الآية."),
        ("books/index.html", "الكتب", books_body(), "الكتب",
         "المتون الكلاسيكية التي تُدرَّس في الأكاديمية، ومعها الشروح المتاحة لكل متن."),
        ("links/index.html", "روابط الأكاديمية", sections.links_page(esc, SITE), "الروابط",
         "كل روابط أكاديمية المستنير الرسمية."),
    ]
    for path, title, body, nav_key, desc in pages:
        key = [h for h, t in NAV if t == nav_key]
        write(path, page(f"{title} — {SITE['name']}", body, active=key[0] if key else "", desc=desc, rel="../", rich=True))

    # الألعاب التفاعلية وحساب الطالب (تتصل بباك-إند almustanir-api)
    write("games/index.html", page(f"الاختبارات والألعاب — {SITE['name']}", students_pages.games_page(esc),
          active="games/", desc="ألعاب تجويد بأسئلة تتغير كل جولة، والنتيجة بتتحفظ في حساب الطالب.", rel="../"))
    write("students/index.html", page(f"حساب الطالب — {SITE['name']}", students_pages.students_page(esc),
          active="students/", desc="حساب الطالب: تسجيل بالاسم والسن ورقم الموبايل، ودخول بكود، وحفظ التقدم.", rel="../"))

    # صفحات الشروح المحمّلة عندنا
    for mslug, rows in SHARH.items():
        for r in rows:
            if not r.get("file"):
                continue
            write(f"books/sharh/{r['slug']}.html",
                  page(f'{r["name"]} — {SITE["name"]}', sharh_page(r, MATN_NAMES.get(mslug, mslug)),
                       active="books/", desc=r["desc"], rel="../../", rich=True, bodycls="inner"))

    # عن الأكاديمية
    ab = json.loads((DATA / "about.json").read_text(encoding="utf-8"))
    vals = "".join(
        f'<div class="card"><h3>{esc(t)}</h3><p>{esc(d)}</p></div>' for t, d in ab["values"])
    progs = "".join(
        f'<div class="card"><h3>{esc(t)}</h3><p>{esc(d)}</p></div>' for t, d in ab["programs"])
    about = f"""<div class="wrap" style="padding:var(--s4) 0 var(--s1)">
      <span class="kicker">عن الأكاديمية</span>
      <h1>{esc(ab["h1"])}</h1>
      <p class="lede">{esc(ab["definition"])}</p>

      <figure class="ab-hero">
        <picture>
          <source srcset="assets/about-wall.webp" type="image/webp">
          <img src="assets/about-wall.jpg" alt="شعار أكاديمية المستنير على حائط ذهبي مضاء من أعلى" width="1000" height="1000" loading="lazy" decoding="async">
        </picture>
      </figure>

      <section class="ab-split">
        <div class="ab-copy prose">
          <h2>الرؤية</h2>
          <p>{esc(ab["vision"])}</p>
          <h2>الرسالة</h2>
          <p>{esc(ab["mission"])}</p>
        </div>
        <figure class="ab-media">
          <picture>
            <source srcset="assets/about-frame.webp" type="image/webp">
            <img src="assets/about-frame.jpg" alt="شعار أكاديمية المستنير في برواز بجانب مصحف ومسبحة" width="1100" height="734" loading="lazy" decoding="async">
          </picture>
        </figure>
      </section>

      <h2 class="ab-h">قيمنا</h2>
      <div class="ab-grid ab-grid-3">{vals}</div>

      <h2 class="ab-h">ما تقدّمه الأكاديمية</h2>
      <div class="ab-grid ab-grid-2">{progs}</div>

      <div class="wrap" style="padding:0">
        <p style="font-size:18px;line-height:1.9;margin:var(--s3) 0 16px">{esc(ab["cta"])}</p>
        <p style="display:flex;gap:10px;flex-wrap:wrap">
          <a class="btn gold" href="mutoon/">تصفّح المتون</a>
          <a class="btn ghost" href="durus/">الدروس والدورات</a>
          <a class="btn ghost" href="contact">تواصل معنا</a>
        </p>
      </div>
    </div>"""
    write("about.html", page(f"عن الأكاديمية — {SITE['name']}", about, active="about.html",
          desc=esc(ab["definition"])[:150], rich=True))
    contact = f"""<div class="wrap prose"><h1>تواصل</h1>
      <p>للتواصل مع الأكاديمية: قناة تليجرام هي القناة الرسمية للمنشورات والاستفسارات، وحساب واتساب الأكاديمية قيد التجهيز وسيُعلن رقمه هنا.</p>
      <div class="contact-ch">
        <a class="cch" href="https://t.me/almustanir1" target="_blank" rel="noopener noreferrer">
          <strong>تليجرام</strong><span>قناة أكاديمية المستنير</span><em>t.me/almustanir1</em></a>
        <div class="cch soon"><strong>واتساب</strong><span>رقم الأكاديمية يُضاف هنا أول ما يُعتمد</span><em>قريبًا</em></div>
      </div>
      <p style="margin-top:22px"><a class="btn gold" href="{SITE['board']}" target="_blank" rel="noopener">افتح سبورة المستنير</a></p>
    </div>"""
    write("contact.html", page(f"تواصل — {SITE['name']}", contact, active="contact",
          desc="قنوات التواصل الرسمية لأكاديمية المستنير.", rich=True))


    # صفحة سياسة الخصوصية
    priv = """<div class="phead"><div class="wrap">
      <span class="kicker">الموقع</span><h1>سياسة الخصوصية</h1>
      <p class="lede">هذه الصفحة تبيّن ما يجمعه موقع أكاديمية المستنير من بيانات، ولماذا، وكيف تتحكم فيها. آخر تحديث: ٢٥ ديسمبر ٢٠٢٦.</p>
      </div></div>
      <div class="wrap prose" style="padding:34px 0 var(--s2)">

      <h2>ما نجمعه</h2>
      <p><strong>ما ترسله بنفسك.</strong> إذا راسلتنا من صفحة «تواصل» فأنت ترسل اسمك وبريدك الإلكتروني ونص رسالتك. نستخدمها للرد عليك ومتابعة طلبك فقط، ولا نستخدمها في أي غرض آخر.</p>
      <p><strong>بيانات تقنية تلقائية.</strong> يقع الموقع على خدمة استضافة (Cloudflare Pages)، وهي تسجّل بيانات الطلبات المعتادة لأي موقع: عنوان IP، ونوع المتصفح والجهاز، والصفحة المطلوبة، ووقت الطلب. الغرض منها تشغيل الموقع وحمايته من إساءة الاستخدام، وهي غير مرتبطة باسمك.</p>
      <p><strong>التحليلات.</strong> لا يستخدم الموقع في الوقت الحالي أي أداة لتحليل الزيارات أو تتبّع السلوك. وإذا أُضيفت أداة من هذا النوع فستُحدَّث هذه الصفحة قبل تشغيلها.</p>

      <h2>الكوكيز</h2>
      <p>لا يضع الموقع كوكيز خاصة به. وقد تضع الاستضافة كوكيز تقنية ضرورية للحماية وتشغيل الصفحات، ولا تُستخدم للتتبّع الإعلاني.</p>

      <h2>الإعلانات</h2>
      <p>الموقع لا يعرض إعلانات في الوقت الحالي. وهو مهيّأ لإضافة إعلانات Google AdSense لاحقًا لدعم استمرار الموقع. وعند تشغيلها فإن Google، بصفتها مورّدًا خارجيًا، قد تستخدم كوكيز لعرض إعلانات لك بحسب زياراتك لهذا الموقع ولمواقع أخرى، وقد تستخدم كوكي DoubleClick لهذا الغرض.</p>
      <p>يمكنك معرفة كيف تستخدم Google البيانات في المواقع الشريكة من هنا: <a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener noreferrer">policies.google.com/technologies/partner-sites</a>، ويمكنك تعطيل الإعلانات المخصّصة من إعدادات إعلانات Google: <a href="https://www.google.com/settings/ads" target="_blank" rel="noopener noreferrer">google.com/settings/ads</a>. وسياسة خصوصية Google نفسها على <a href="https://policies.google.com/privacy" target="_blank" rel="noopener noreferrer">policies.google.com/privacy</a>.</p>

      <h2>حساب الطالب</h2>
      <p><strong>ما نحفظه.</strong> عند إنشاء حساب طالب نحفظ ثلاثة أشياء فقط: الاسم، والسن، ورقم الموبايل. لا نطلب بريدًا إلكترونيًا ولا كلمة مرور، ولا نحفظ أي منهما.</p>
      <p><strong>لماذا.</strong> رقم الموبايل يُستخدم لإرسال كود الدخول عند كل تسجيل دخول، والاسم والسن لظهور الحساب وتقدّمه بشكل صحيح. وتُحفظ نتائج الألعاب والتقدّم داخل الحساب ليكمّل الطالب من حيث توقّف.</p>
      <p><strong>أين تُحفظ.</strong> تُحفظ بيانات الحساب عند الأكاديمية على خدمة Cloudflare، ولا تُرسل إلى أي جهة أخرى.</p>
      <p><strong>ما لا نفعله.</strong> لا نبيع بيانات الحساب ولا نتاجر بها ولا نشاركها مع أي طرف لأي غرض تسويقي، ولا نستخدمها في غير الدخول وحفظ التقدّم.</p>
      <p><strong>طلبه وحذفه.</strong> يمكنك في أي وقت أن تطلب نسخة مما نحفظه عن حسابك، أو تصحيحه، أو حذف الحساب وكل ما فيه، من <a href="contact">صفحة التواصل</a>. ونحذف الحساب عند الطلب ولا نحتفظ بشيء بعده. وإذا كان الطالب دون سن الرشد فالحذف يُطلب من وليّ أمره.</p>

      <h2>مشاركة البيانات</h2>
      <p>لا نبيع بياناتك ولا نؤجّرها ولا نتاجر بها. ولا نشاركها إلا مع مزوّدي الخدمة الذين يقومون بتشغيل الموقع (الاستضافة، والبريد الذي نستقبل عليه رسائلك)، وبالحد اللازم لتقديم الخدمة، أو إذا ألزمنا بذلك القانون.</p>

      <h2>مدة الاحتفاظ</h2>
      <p>تُحفظ رسائل التواصل للمدة اللازمة للرد والمتابعة، وتُحذف عند طلبك. أما سجلات الاستضافة التقنية فتتبع مدة الاحتفاظ المعتادة لدى مزوّد الاستضافة.</p>

      <h2>حقوقك</h2>
      <p>يمكنك أن تطلب الاطلاع على ما وصلنا منك، أو تصحيحه، أو حذفه، عبر <a href="contact">صفحة التواصل</a>، وسنستجيب في حدود ما يسمح به النظام.</p>

      <h2>الأطفال</h2>
      <p>الموقع تعليمي موجّه لطلاب العلم عمومًا، ولا يجمع بيانات عن قصد من الأطفال دون سن الثالثة عشرة. وإذا وصلتنا بيانات من طفل وطلب وليّ أمره حذفها حذفناها.</p>

      <h2>تعديلات على هذه السياسة</h2>
      <p>قد تُحدَّث هذه الصفحة عند تغيّر ما نجمعه أو عند تشغيل خدمة جديدة، ويُذكر تاريخ آخر تحديث في أعلاها.</p>

      <h2>التواصل</h2>
      <p>لأي سؤال عن الخصوصية راسلنا من <a href="contact">صفحة التواصل</a>.</p>
      </div>"""
    write("privacy.html", page(f"سياسة الخصوصية — {SITE['name']}", priv, active="", desc="سياسة خصوصية موقع أكاديمية المستنير: ما يُجمع من بيانات، والكوكيز، والإعلانات، وكيف تتحكم في بياناتك.", rel="../", rich=True, bodycls="inner"))

    # صفحة شروط الاستخدام
    terms = """<div class="phead"><div class="wrap">
      <span class="kicker">الموقع</span><h1>شروط الاستخدام</h1>
      <p class="lede">باستخدامك موقع أكاديمية المستنير فإنك توافق على هذه الشروط. آخر تحديث: ٢٤ ديسمبر ٢٠٢٦.</p>
      </div></div>
      <div class="wrap prose" style="padding:34px 0 var(--s2)">

      <h2>طبيعة الموقع</h2>
      <p>الموقع تعليمي يقدّم متون التجويد والحديث والنحو والعقيدة وغيرها، مع نبذة عن كل متن وناظمه، وشروح متاحة للتحميل، ومواد صوتية ومرئية.</p>

      <h2>المحتوى والاستخدام</h2>
      <p>نصوص المتون نصوص علمية قديمة، ومصادرها الأصلية في الملك العام. أما اختيار النصوص ومراجعتها، والصفحات، والتصميم، والملفات التي أُعدّت في الأكاديمية فهي جهد الأكاديمية.</p>
      <p>يُسمح باستخدام المحتوى للاطلاع والتعليم والتحفيظ، ونقله مع ذكر المصدر، ولا يجوز تغيير النصوص الشرعية أو تحريفها، ولا استعمال اسم الأكاديمية أو شعارها بما يوهم بأن ما ليس منها منها.</p>

      <h2>دقة المعلومات</h2>
      <p>نحرص على نقل النصوص كما وردت في مصادرها، ومراجعة ما ننشره. ومع ذلك قد يقع خطأ أو سهو، ونرحّب بمن ينبّهنا إليه من <a href="contact">صفحة التواصل</a> لنصحّحه.</p>

      <h2>الإعلانات</h2>
      <p>قد نضيف إعلانات في الموقع للمساعدة في استمراره. ولا نتحكم في محتوى المواقع التي تظهر إعلاناتها، ولا نتحمل مسؤولية ما فيها.</p>

      <h2>الروابط الخارجية</h2>
      <p>قد تحتوي بعض الصفحات روابط لمواقع أخرى. لا نتحمل مسؤولية محتواها أو سياساتها، ومراجعة تلك السياسات مسؤولية الزائر.</p>

      <h2>استمرار الخدمة</h2>
      <p>قد يتوقف الموقع مؤقتًا للصيانة أو التحديث، ولا نضمن استمراره دون انقطاع، ولا نتحمل مسؤولية أي انقطاع خارج إرادتنا.</p>

      <h2>تعديل الشروط</h2>
      <p>قد نحدّث هذه الشروط، ويُذكر تاريخ آخر تحديث في أعلى الصفحة، ويُعدّ استمرارك في استخدام الموقع قبولًا بالنسخة المحدّثة.</p>

      <h2>التواصل</h2>
      <p>لأي استفسار عن هذه الشروط راسلنا من <a href="contact">صفحة التواصل</a>.</p>
      </div>"""
    write("terms.html", page(f"شروط الاستخدام — {SITE['name']}", terms, active="", desc="شروط استخدام موقع أكاديمية المستنير: طبيعة المحتوى، والاستخدام المسموح، والإعلانات، والمسؤوليات.", rel="../", rich=True, bodycls="inner"))

    # sitemap / robots / 404
    BASE = BASE_URL
    urls = sorted(str(q.relative_to(PUB)) for q in PUB.rglob("*.html"))
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        if u == "404.html":
            continue
        loc = u[:-len("index.html")] if u.endswith("index.html") else u
        sm.append(f"  <url><loc>{BASE}/{loc}</loc></url>")
    sm.append("</urlset>")
    (PUB / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
    (PUB / "_headers").write_text("""/*
  X-Frame-Options: DENY
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: geolocation=(), microphone=(), camera=(), payment=()
  Cross-Origin-Opener-Policy: same-origin
  Content-Security-Policy: default-src 'self'; img-src 'self' data: https://i.ytimg.com https://cdn.jsdelivr.net https://pagead2.googlesyndication.com https://*.googlesyndication.com https://*.doubleclick.net; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; script-src 'self' 'unsafe-inline' https://pagead2.googlesyndication.com https://*.googlesyndication.com https://*.google.com https://*.doubleclick.net; connect-src 'self' https://almustanir-api.mostanir.workers.dev https://pagead2.googlesyndication.com https://*.googlesyndication.com https://*.doubleclick.net; frame-src https://googleads.g.doubleclick.net https://tpc.googlesyndication.com https://www.google.com; frame-ancestors 'none'; base-uri 'self'; form-action 'none'; object-src 'none'

/downloads/*
  Content-Disposition: inline
  X-Content-Type-Options: nosniff
""", encoding="utf-8")
    red = ["/ktb /books 301", "/ktb/ /books 301"]
    # مسارات اتشالت: تحويل دائم بدل الاعتماد على انتهاء كاش الحافة.
    # أي متن يرجع جاهز في الملف بيتشال تحويله تلقائيًا.
    ready_slugs = {m["slug"] for m in MUTOON_READY}
    for gone in ("al-jazariyyah", "al-sullam-al-munawraq", "alfiyyat-al-sira"):
        if gone in ready_slugs:
            continue
        red += [f"/mutoon/{gone} /mutoon/ 301", f"/mutoon/{gone}.html /mutoon/ 301"]
    for gone in ("al-rahbiyyah", "al-sullam-al-munawraq", "alfiyyat-al-sira"):
        if (PUB / "downloads" / f"{gone}.pdf").exists():
            continue
        red.append(f"/downloads/{gone}.pdf /mutoon/ 301")
    red.append("/downloads/sharh/fath-al-aqfal.pdf /books/ 301")
    red.append("/books/sharh/fath-al-aqfal /books/ 301")
    red.append("/books/sharh/fath-al-aqfal.html /books/ 301")
    # روابط قديمة كانت بتوصل 404: /books/<slug> بقت /mutoon/<slug>
    for _m in MUTOON:
        _s = _m["slug"]
        red += [f"/books/{_s} /mutoon/{_s} 301", f"/books/{_s}.html /mutoon/{_s} 301"]
    (PUB / "_redirects").write_text("\n".join(red) + "\n", encoding="utf-8")
    (PUB / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    # ads.txt: بيفضل فاضي لحد ما يتحط معرّف ناشر أدسنس المعتمد.
    (PUB / "ads.txt").write_text(
        "google.com, pub-6313865773401243, DIRECT, f08c47fec0942fa0\n", encoding="utf-8")
    write("404.html", page("الصفحة غير موجودة — " + SITE["name"],
        """<div class="wrap" style="padding:60px 0;text-align:center">
        <h1>الصفحة غير موجودة</h1>
        <p class="lede">الرابط الذي طلبته غير متاح. يمكنك العودة إلى الرئيسية أو إلى مكتبة المتون.</p>
        <p style="margin-top:20px"><a class="btn gold" href="/">الرئيسية</a>
        <a class="btn" href="/mutoon/" style="margin-inline-start:8px">المتون</a></p></div>""",
        desc="الصفحة غير موجودة في موقع أكاديمية المستنير.", rel="/", rich=True))

    print("pages:", sorted(str(p.relative_to(PUB)) for p in PUB.rglob("*.html")))

if __name__ == "__main__":
    main()
