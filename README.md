# أكاديمية المستنير — الموقع

موقع ثابت (HTML/CSS) لأكاديمية المستنير لتحفيظ القرآن الكريم والعلوم الشرعية.
الواجهة عربية من اليمين إلى اليسار، والزخارف كلها SVG/CSS، والخطوط عبر Google Fonts (Amiri + Cairo).

## البنية
- `build.py` — مولّد الصفحات الثابتة (يقرأ `content.py` و`sections.py` و`data/`).
- `content.py` — نصوص الموقع: بيانات الأكاديمية، نبذات المتون، فهرس الكتب، المقالات، قائمة الشروح.
- `sections.py` — صفحات: الدروس، الكتب، السبورة، الحلقات، الألعاب، الروابط.
- `mkpdf.py` — توليد PDF للمتون من ملفات JSON (Chrome headless).
- `data/` — `tuhfat-al-atfal.json` (أبيات المتن)، `about.json` (التعريف/الرؤية/الرسالة)، `links.json`، `videos.json`، `logo.png`، `brand.png`.
- `public/` — الموقع المبني (هو ما يُنشر).

## البناء
```
python3 mkpdf.py   # ملفات PDF للمتون داخل public/downloads
python3 build.py   # بناء public/
```

## تعديل المحتوى
- الروابط: `data/links.json` (name, url, icon, order).
- الفيديوهات: `data/videos.json` (id, title, type: episode|short, date).
- التعريف والرؤية والرسالة: `data/about.json`.

## النشر
Cloudflare Pages — مشروع `almustanir-academy`، مجلد النشر `public`.
