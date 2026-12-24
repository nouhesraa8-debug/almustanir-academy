# -*- coding: utf-8 -*-
"""توليد PDF للمتون من ملفات JSON بهوية الموقع (Chrome headless)."""
import json, subprocess, pathlib, sys, os, html as H
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from content import SITE, MATNS

ROOT = pathlib.Path(__file__).parent
DATA = ROOT / "data"
PUB = ROOT / "public"
OUT = PUB / "downloads"
TMP = pathlib.Path("/tmp/pdfbuild")
CHROME = "/usr/bin/google-chrome"

def to_ar(n):
    return str(n).translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))

def e(s):
    return H.escape(s or "")

CSS = """
@font-face{font-family:'Amiri';src:local('Amiri');}
*{box-sizing:border-box}
@page{size:A5;margin:16mm 14mm 18mm}
body{font-family:'Amiri','Noto Naskh Arabic',serif;direction:rtl;color:#16281f;margin:0;font-size:12.5pt;line-height:1.9}
.cover{height:170mm;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;page-break-after:always}
.cover img{width:62mm;height:62mm;border-radius:50%}
.cover .acad{font-family:'Cairo',sans-serif;font-weight:800;font-size:11pt;color:#0d4836;margin-top:10mm;letter-spacing:.2px}
.cover h1{font-size:24pt;margin:8mm 0 3mm;color:#08301f;line-height:1.35}
.cover .au{font-size:13pt;color:#4a584f}
.cover .hint{font-family:'Cairo',sans-serif;font-size:9.5pt;color:#6d7a71;margin-top:6mm}
.cover .rule{width:38mm;height:2px;background:#e7c979;margin:6mm auto}
h2.sec{font-family:'Cairo',sans-serif;font-size:13pt;font-weight:800;color:#0d4836;
  border-bottom:1.5px solid #e7c979;padding-bottom:3px;margin:6.5mm 0 3mm;page-break-after:avoid}
.bayt{display:flex;gap:4mm;align-items:flex-start;margin:0 0 3.2mm;page-break-inside:avoid}
.bayt .n{font-family:'Cairo',sans-serif;font-size:8pt;color:#a08b3f;border:1px solid #e3ddc9;
  border-radius:50%;width:7mm;height:7mm;display:flex;align-items:center;justify-content:center;flex:none;margin-top:1.5mm}
.bayt .t{flex:1;font-size:14pt;line-height:1.85}
.bayt .t .h1,.bayt .t .h2{display:block}
.src{font-family:'Cairo',sans-serif;font-size:8pt;color:#6d7a71;border-top:1px solid #e3ddc9;padding-top:3mm;margin-top:8mm}
.end{font-family:'Cairo',sans-serif;font-size:9pt;color:#6d7a71;text-align:center;margin-top:10mm}
"""

def build_html(slug, d):
    parts = [f"""<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<title>{e(d.get('title'))}</title>
<link href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Cairo:wght@600;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>"""]
    parts.append(f"""<div class="cover">
      <img src="{(PUB/'assets'/'logo.png').as_uri()}" alt="">
      <div class="acad">{e(SITE['full'])}</div>
      <div class="rule"></div>
      <h1>{e(d.get('title'))}</h1>
      <div class="au">{e(d.get('author'))}</div>
      <div class="hint">نص المتن مرقّمًا على أبوابه · {to_ar(len(d.get('bayts') or []))} بيتًا</div>
    </div>""")
    by_n = {b["n"]: b for b in (d.get("bayts") or [])}
    for sec in d.get("sections") or []:
        parts.append(f'<h2 class="sec">{e(sec["title"])}</h2>')
        for n in range(sec["from"], sec["to"] + 1):
            b = by_n.get(n)
            if not b:
                continue
            parts.append(f'<div class="bayt"><div class="n">{to_ar(n)}</div><div class="t">'
                         f'<span class="h1">{e(b["a"])}</span><span class="h2">{e(b["b"])}</span></div></div>')
    parts.append('</body></html>')
    return "".join(parts)

def main():
    TMP.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for f in sorted(DATA.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        if not isinstance(d, dict):
            continue
        slug = d.get("id") or f.stem
        if not d.get("bayts"):
            continue
        src = TMP / f"{slug}.html"
        src.write_text(build_html(slug, d), encoding="utf-8")
        pdf = OUT / f"{slug}.pdf"
        cmd = [CHROME, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
               "--no-pdf-header-footer", "--virtual-time-budget=20000",
               f"--print-to-pdf={pdf}", src.as_uri()]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if not pdf.exists():
            print("FAILED", slug, r.stderr[-600:])
            continue
        pages = ""
        try:
            info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
            for line in info.splitlines():
                if line.startswith("Pages:"):
                    pages = line.split(":")[1].strip()
        except Exception:
            pass
        kb = pdf.stat().st_size / 1024
        manifest[slug] = {"file": f"{slug}.pdf", "pages": pages, "kb": round(kb, 1),
                          "size": (f"{kb/1024:.1f} م.ب" if kb >= 1024 else f"{round(kb)} ك.ب")}
        print(slug, manifest[slug])
    (ROOT / "pdf_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")

if __name__ == "__main__":
    main()
