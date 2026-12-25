# -*- coding: utf-8 -*-
"""صفحات الأقسام: الدروس، الكتب، السبورة، الحلقات، الألعاب، الروابط."""
import json, pathlib

ROOT = pathlib.Path(__file__).parent
DATA = ROOT / "data"

def load(name, default):
    p = DATA / name
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return default

COURSE = {
    "title": "دورة المستنير في علم التجويد",
    "desc": "دورة كاملة في علم التجويد، عشرة دروس، كل درس بشرائحه وملاحظات المعلمة ومراجعه.",
    "lessons": [
        ("مقدمة في علم التجويد", "تعريف التجويد وحكمه وفضله، واستمداده، وغايته، واللحن الجلي واللحن الخفي."),
        ("أحكام النون الساكنة والتنوين", "الإظهار والإدغام والإقلاب والإخفاء، وحروف كل حكم، وأمثلة وتدريبات."),
        ("الميم الساكنة والغنة", "الإخفاء الشفوي والإدغام والإظهار، والغنة في الميم والنون المشددتين."),
        ("بقية الحروف والأداء", "أحكام لام التعريف ولام الفعل، والمتماثلين والمتقاربين والمتجانسين."),
        ("المدود", "المد الطبيعي وأقسام المد الفرعي: المتصل والمنفصل والعارض للوقف والبدل واللازم."),
        ("الوقف والابتداء", "أقسام الوقف، وعلامات الوقف في المصحف، وكيف يبدأ القارئ."),
        ("القراءة وتطبيق الأحكام", "تطبيق الأحكام على نص قرآني كامل، وتحليل الأخطاء الشائعة."),
        ("مخارج الحروف", "المخارج الخمسة: الجوف والحلق واللسان والشفتان والخيشوم، وحروف كل مخرج."),
        ("صفات الحروف", "الصفات التي لها ضد والصفات التي لا ضد لها، وأثرها في الأداء."),
        ("دليل المعلمة", "خطة تدريس الدورة، وتوزيع الدروس، وأوراق المتابعة والتقييم."),
    ],
}

BOARD = {
    "features": [
        ("عرض المتون", "تُعرض الأبيات على السبورة، ويُفتح المتن من مكتبة المتون مباشرة."),
        ("الشرح المباشر", "قلم وتمييز وممحاة وليزر ونص، مع تراجع وإعادة."),
        ("صفحات متعددة", "أكثر من صفحة في الجلسة، ووضع تركيز لعرض نظيف."),
        ("مشاركة الحصة", "رابط مشاركة ونسخ سريع، والمشاركون يظهرون للمعلمة."),
        ("ألعاب ونقاط", "لعبة مخارج الحروف ولوحة نقاط للمشاركين."),
    ],
    "steps": [
        "افتح السبورة من الزر أسفل الصفحة.",
        "اختر «المتون» من القائمة وافتح المتن الذي تشرحه.",
        "اشرح بالقلم أو التمييز، وانتقل إلى صفحة جديدة عند الحاجة.",
        "شارك الرابط مع الطلاب، أو استخدم «نسخ الرابط».",
    ],
}

GAMES = [
    {"name": "لعبة مخارج الحروف", "url": "https://sb.mostanir.workers.dev/games-tajweed",
     "desc": "يظهر لك حرف، وتختار المخرج الصحيح من المخارج الخمسة: الجوف والحلق واللسان والشفتان والخيشوم. عشرة أسئلة، ونقطة لكل إجابة صحيحة، والنقاط المتتالية تزيد المجموع."},
]


def links():
    return load("links.json", [])

def videos():
    return load("videos.json", [])

def lessons_page(esc, to_ar, sizes=None):
    sizes = sizes or {}
    def kb(n):
        return f'{round(n/1024)} ك.ب'
    rows = []
    for i, (t, d) in enumerate(COURSE["lessons"]):
        n = i + 1
        sz = sizes.get(n) or sizes.get(str(n)) or {}
        meta = []
        if sz.get("pdf"): meta.append(f'PDF · {kb(sz["pdf"])}')
        if sz.get("pptx"): meta.append(f'PowerPoint · {kb(sz["pptx"])}')
        rows.append(
            f'<div class="lrow"><div class="lnum">{to_ar(n)}</div>'
            f'<div class="lbody"><div class="lname">الدرس {to_ar(n)}: {esc(t)}</div>'
            f'<div class="ldesc">{esc(d)}</div>'
            f'<div class="lmeta">{" · ".join(meta)}</div></div>'
            f'<div class="lact">'
            f'<a class="btn gold small" href="lesson-{n:02d}.pdf" target="_blank" rel="noopener">افتح الدرس</a>'
            f'<a class="btn ghost small" href="lesson-{n:02d}.pptx" download>PowerPoint</a>'
            f'</div></div>')
    rows = "".join(rows)
    return f"""<div class="wrap" style="padding:26px 0 10px">
      <div class="lesson-head"><h1>{esc(COURSE["title"])}</h1><p>{esc(COURSE["desc"])}</p></div>
      <div class="note" style="margin-bottom:18px">الدروس العشرة كاملة: {to_ar(256)} شريحة، وكل درس بمراجعه.
      كل درس متاح كملف PDF للقراءة، وملف PowerPoint للتحميل والتعديل.</div>
      <div class="llist">{rows}</div>
      <div class="cards" style="margin-top:24px">
        <a class="card" href="../mutoon/tuhfat-al-atfal.html"><h3>متن الدورة</h3>
          <p>تحفة الأطفال: الأبيات مرقّمة على أبوابها مع بحث سريع، ونبذة عن الناظم.</p><span class="more">افتح المتن ←</span></a>
        <a class="card" href="../games/"><h3>تدرّب على المخارج</h3>
          <p>لعبة مخارج الحروف: عشرة أسئلة على المخارج الخمسة.</p><span class="more">العب ←</span></a>
      </div>
    </div>"""

def board_page(esc, SITE):
    feats = "".join(f'<div class="card"><h3>{esc(t)}</h3><p>{esc(d)}</p></div>' for t, d in BOARD["features"])
    steps = "".join(f"<li>{esc(s)}</li>" for s in BOARD["steps"])
    return f"""<div class="wrap" style="padding:26px 0 10px">
      <h1>سبورة المستنير</h1>
      <p class="lede">سبورة تفاعلية للحصص: عرض المتون، والشرح بالقلم والتمييز، وصفحات متعددة، ومشاركة الحصة مع الطلاب.</p>
      <p><a class="btn gold" href="{SITE['board']}" target="_blank" rel="noopener">افتح السبورة</a></p>
      <h2 style="font-size:20px;margin:26px 0 10px">ما فيها</h2>
      <div class="cards">{feats}</div>
      <h2 style="font-size:20px;margin:26px 0 6px">كيف تبدأ</h2>
      <ol class="steps">{steps}</ol>
    </div>"""

def games_page(esc):
    cards = "".join(
        f'<div class="card"><h3>{esc(g["name"])}</h3><p>{esc(g["desc"])}</p>'
        f'<p style="margin-top:12px"><a class="btn gold small" href="{g["url"]}" target="_blank" rel="noopener">ابدأ اللعب</a></p></div>'
        for g in GAMES)
    return f"""<div class="wrap" style="padding:26px 0 10px">
      <h1>الاختبارات والألعاب</h1>
      <p class="lede">ألعاب قصيرة تُثبّت ما في المتون والدروس، وتُستخدم في الحصة أو في المراجعة.</p>
      <div class="cards">{cards}</div>
    </div>"""

def videos_page(esc, to_ar):
    vs = videos()
    CH = "https://www.youtube.com/channel/UC_ZzPSMFvbhKIWw3K6EJrbA/"
    def d_ar(d):
        if not d:
            return ""
        y, m, dd = d.split("-")
        return f"{to_ar(int(dd))}/{to_ar(int(m))}/{to_ar(int(y))}"
    if vs:
        def key(v):
            return v.get("date") or "0000-00-00"

        def card(v, cls=""):
            short = v.get("type") == "short"
            kind = "شورت" if short else "حلقة"
            url = (f"https://www.youtube.com/shorts/{v['id']}" if short
                   else f"https://www.youtube.com/watch?v={v['id']}")
            bits = [kind]
            if v.get("series"):
                bits.append(esc(v["series"]))
            if v.get("duration"):
                bits.append(esc(v["duration"]))
            if v.get("date"):
                bits.append(d_ar(v["date"]))
            return (f'<a class="card vcard {cls}" href="{url}" target="_blank" rel="noopener">'
                    f'<img src="https://i.ytimg.com/vi/{v["id"]}/hqdefault.jpg" alt="" loading="lazy" width="480" height="360">'
                    f'<div class="vbody"><h3>{esc(v.get("title",""))}</h3>'
                    f'<p>{" · ".join(bits)}</p></div></a>')

        ordered = sorted(vs, key=key, reverse=True)
        feat = card(ordered[0], "vfeat")
        rest = "".join(card(v) for v in ordered[1:])
        grid = (f'<div class="vfeatwrap">{feat}</div>'
                f'<div class="vgrid">{rest}</div>')
    else:
        grid = '<div class="note">الحلقات تُنشر على قناة الأكاديمية على يوتيوب.</div>'
    return f"""<div class="wrap" style="padding:26px 0 10px">
      <h1>الحلقات والفيديوهات</h1>
      <p class="lede">سلاسل الأكاديمية المرئية على يوتيوب: «نبض الآية» و«كن مستنير»، ومعها الشورتس والمواعظ القصيرة.</p>
      <div class="cards">
        <a class="card" href="{CH}" target="_blank" rel="noopener"><h3>قناة الأكاديمية على يوتيوب</h3>
          <p>أكاديمية المستنير لتحفيظ القران الكريم — كل الحلقات والشورتس.</p>
          <span class="more">افتح القناة ←</span></a>
        <a class="card" href="https://t.me/almustanir1" target="_blank" rel="noopener"><h3>قناة تليجرام</h3>
          <p>منشورات المتون والحلقات أولًا بأول.</p>
          <span class="more">افتح القناة ←</span></a>
        <a class="card" href="https://t.me/AlMustaneerBot" target="_blank" rel="noopener"><h3>بوت المستنير</h3>
          <p>البوت على تليجرام: منشورات المتون ومراجعتها.</p>
          <span class="more">افتح البوت ←</span></a>
      </div>
      <h2 style="font-size:20px;margin:26px 0 4px">الفيديوهات المنشورة</h2>
      <p class="sub">مرتّبة من الأحدث إلى الأقدم — أول كارت هو أحدث فيديو، والباقي بعده، واللي بلا تاريخ في آخر القائمة.</p>
      {grid}
    </div>"""

def links_page(esc, SITE):
    ls = links()
    cards = "".join(
        f'<a class="card lcard" href="{l["url"]}" target="_blank" rel="noopener">'
        f'<div><h3>{esc(l["label"])}</h3><p>{esc(l.get("note",""))}</p>'
        f'<span class="lurl">{esc(l["url"].replace("https://",""))}</span></div></a>'
        for l in sorted(ls, key=lambda x: x.get("order", 99)))
    return f"""<div class="wrap" style="padding:var(--s4) 0 var(--s1)">
      <h1>روابط الأكاديمية</h1>
      <p class="lede">كل روابط الأكاديمية الرسمية في مكان واحد.</p>
      <div class="lgrid">{cards}</div>
      <h2 style="margin-top:var(--s4)">تواصل معنا</h2>
      <details class="acc" name="links" open>
        <summary><span>قنوات التواصل الرسمية</span></summary>
        <div class="acc-body"><div class="contact-ch">
          <a class="cch" href="https://t.me/almustanir1" target="_blank" rel="noopener noreferrer">
            <strong>تليجرام</strong><span>قناة أكاديمية المستنير: المنشورات والاستفسارات.</span><em>t.me/almustanir1</em></a>
          <div class="cch soon"><strong>واتساب</strong><span>رقم الأكاديمية يُضاف هنا أول ما يُعتمد.</span><em>قريبًا</em></div>
        </div></div>
      </details>
    </div>"""

def footer_links(esc):
    ls = [l for l in sorted(links(), key=lambda x: x.get("order", 99)) if l.get("footer", True)]
    return "".join(f'<a href="{l["url"]}" target="_blank" rel="noopener">{esc(l["label"])}</a>' for l in ls)
