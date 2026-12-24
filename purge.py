#!/usr/bin/env python3
"""مسح كاش الحافة للمسارات المحذوفة: نضع ملفات مؤقتة بـ no-store، ننشر، ثم نحذفها وننشر تاني."""
import sys, pathlib, json

ROOT = pathlib.Path(__file__).parent
PUB = ROOT / "public"

PATHS = [
    "mutoon/al-jazariyyah.html",
    "mutoon/al-rahbiyyah.html",
    "mutoon/al-sullam-al-munawraq.html",
    "mutoon/alfiyyat-al-sira.html",
    "downloads/al-rahbiyyah.pdf",
    "downloads/al-sullam-al-munawraq.pdf",
    "downloads/alfiyyat-al-sira.pdf",
    "downloads/sharh/fath-al-aqfal.pdf",
]

MARK = "# --- purge-placeholders ---"

HTML = """<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8">
<title>انتقلت الصفحة</title><meta name="robots" content="noindex">
<p>هذا الرابط لم يعد مستخدمًا.</p></html>
"""


def add():
    for p in PATHS:
        f = PUB / p
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(HTML, encoding="utf-8")
    h = PUB / "_headers"
    t = h.read_text(encoding="utf-8")
    if MARK in t:
        return
    block = [MARK]
    for p in PATHS:
        url = "/" + p
        if p.endswith(".html"):
            block.append(url[:-5])
            block.append(url)
        else:
            block.append(url)
        block.append("  Cache-Control: no-store")
        block.append("")
    h.write_text(t.rstrip("\n") + "\n\n" + "\n".join(block), encoding="utf-8")
    print("placeholders added:", len(PATHS))


def remove():
    for p in PATHS:
        f = PUB / p
        if f.exists():
            f.unlink()
    h = PUB / "_headers"
    t = h.read_text(encoding="utf-8")
    if MARK in t:
        t = t.split(MARK)[0].rstrip("\n") + "\n"
        h.write_text(t, encoding="utf-8")
    print("placeholders removed")


if __name__ == "__main__":
    {"add": add, "remove": remove}[sys.argv[1]]()
