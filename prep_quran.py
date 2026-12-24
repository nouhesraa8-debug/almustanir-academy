# -*- coding: utf-8 -*-
"""تجهيز نص المصحف من مصادر مجمع الملك فهد إلى ملفات صغيرة لكل سورة.

النص يُنقل كما هو من المصدر، ويُزال منه رقم الآية الأخير فقط لأنه يُعرض كعلامة مستقلة.
"""
import json, pathlib, re, collections

ROOT = pathlib.Path(__file__).parent
SRC = ROOT / "data" / "quran-src"
OUT = ROOT / "public" / "assets" / "quran"

RIWAYAT = [
    # id, الاسم المعروض, إصدار حزمة مجمع الملك فهد, إصدار الخط
    ("hafs",   "حفص عن عاصم",  "hafsData v18",   "18"),
    ("shouba", "شعبة عن عاصم", "ShoubaData v08", "8"),
    ("qaloon", "قالون عن نافع", "QaloonData v10", "10"),
    ("warsh",  "ورش عن نافع",  "warshData v10",  "10"),
]

AR_DIGITS = "٠١٢٣٤٥٦٧٨٩"
def ar(n):
    return str(n).translate(str.maketrans("0123456789", AR_DIGITS))

TASHKEEL = re.compile(r"[\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
def plain_name(t):
    return TASHKEEL.sub("", t).strip()

def strip_number(t):
    """يزيل رقم الآية المطبوع في آخر النص (أرقام عربية أو هندية)."""
    return re.sub(r"\s*[\u0660-\u0669\u06F0-\u06F9]+\s*$", "", t).strip()


def build_pages(rid, rows, names):
    """يبني صفحات المصحف على تقسيم الرواية نفسها: ملف لكل جزء فيه صفحاته."""
    out = OUT / rid
    pages = collections.OrderedDict()
    for a in rows:
        pg = int(re.split(r"[-–]", str(a.get("page")))[0])
        pages.setdefault(pg, []).append(a)
    meta = []
    by_juz = collections.OrderedDict()
    for pg in sorted(pages):
        rows_p = pages[pg]
        juz = int(rows_p[0]["jozz"])
        surahs = []
        for a in rows_p:
            sn = a.get("sura_no") or a.get("sora")
            if sn not in surahs:
                surahs.append(sn)
        by_juz.setdefault(juz, []).append({
            "p": pg,
            "juz": juz,
            "surahs": [{"n": sn, "name": names.get(sn, "")} for sn in surahs],
            "ayat": [{"s": (a.get("sura_no") or a.get("sora")), "n": a["aya_no"],
                      "t": strip_number(a["aya_text"])} for a in rows_p],
        })
        meta.append({"p": pg, "juz": juz, "s": surahs[0]})
    for juz, plist in by_juz.items():
        (out / f"j{juz}.json").write_text(
            json.dumps({"juz": juz, "pages": plist}, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8")
    (out / "pages.json").write_text(json.dumps(meta, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    # أول صفحة لكل سورة
    first = {}
    for m in meta:
        for a in pages[m["p"]]:
            sn = a.get("sura_no") or a.get("sora")
            if sn not in first:
                first[sn] = m["p"]
    return first

def main():
    names = {}
    for rid, *_ in RIWAYAT:
        d = json.loads((SRC / f"{rid}.json").read_text(encoding="utf-8"))
        by = collections.OrderedDict()
        for a in d:
            s = a.get("sura_no") or a.get("sora")
            nm = plain_name(a.get("sura_name_ar") or a.get("sora_name_ar") or "")
            if nm and not names.get(s):
                names[s] = nm
            by.setdefault(s, []).append(a)
        out = OUT / rid
        out.mkdir(parents=True, exist_ok=True)
        index = []
        for s, ayat in by.items():
            ayat.sort(key=lambda x: x["aya_no"])
            texts = [strip_number(x["aya_text"]) for x in ayat]
            nums = [x["aya_no"] for x in ayat]
            assert nums == list(range(1, len(nums) + 1)), (rid, s, nums[:3])
            (out / f"{s}.json").write_text(
                json.dumps({"s": s, "name": names[s], "ayat": texts}, ensure_ascii=False, separators=(",", ":")),
                encoding="utf-8")
            index.append({"n": s, "name": names[s], "ayat": len(texts)})
        firstpage = build_pages(rid, d, names)
        for it in index:
            it["page"] = firstpage.get(it["n"], 1)
        (out / "index.json").write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        total = sum(i["ayat"] for i in index)
        pm = json.loads((out / "pages.json").read_text(encoding="utf-8"))
        print(rid, "surahs", len(index), "ayat", total, "pages", len(pm), "juz", len({x["juz"] for x in pm}))

if __name__ == "__main__":
    main()
