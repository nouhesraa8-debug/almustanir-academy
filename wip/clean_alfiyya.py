# -*- coding: utf-8 -*-
import json, re, pathlib
raw = json.load(open('wip/alfiyyat-al-sira-raw.json'))
bayts = {b['n']: b for b in raw['bayts']}
secs = raw['sections']

FIX = {
    'ألحجر': 'الحجر', 'ألله': 'الله', 'ألعيص،': 'العيص،', 'أللليل': 'الليل',
    'ألعرنيين': 'العرنيين', 'ألعمران': 'العمران', 'ألفلس-': 'الفلس -',
}
DROP = {1, 130}                      # basmala prose + editorial gloss
LAST = 1034                          # آخر بيت في المتن؛ ما بعده سماعات النسخ

def clean(t):
    t = re.sub(r'\s*ms\d+\s*', ' ', t or '')
    t = re.sub(r'\s+', ' ', t).strip()
    t = re.sub(r'\s+([،؛:.])', r'\1', t)
    t = re.sub(r'\s*،\s*', '، ', t)
    t = t.replace(' ,', '،')
    words = [FIX.get(w, w) for w in t.split(' ')]
    t = ' '.join(words)
    t = t.replace(' - ', ' - ').strip()
    return t

kept = [n for n in range(2, LAST + 1) if n not in DROP]
newnum = {old: i + 1 for i, old in enumerate(kept)}
out_bayts = []
for old in kept:
    b = bayts[old]
    out_bayts.append({'n': newnum[old], 'a': clean(b['a']), 'b': clean(b['b'])})

real = [s for s in secs if s['from'] <= LAST]
out_secs = []
for s in real:
    ns = [newnum[n] for n in range(s['from'], min(s['to'], LAST) + 1) if n in newnum]
    if not ns:
        continue
    title = s['title']
    if title.startswith('[') and title.endswith(']'):
        title = 'المقدمة'
    out_secs.append({'title': title, 'from': ns[0], 'to': ns[-1]})

data = {
    'id': 'alfiyyat-al-sira',
    'title': 'ألفية السيرة (نظم الدرر السنية في السير الزكية)',
    'short': 'ألفية السيرة',
    'author': 'الحافظ العراقي (ت ٨٠٦هـ)',
    'field': 'السيرة',
    'count': len(out_bayts),
    'sections': out_secs,
    'bayts': out_bayts,
    'sources': ['OpenITI: 0806IbnHusaynZaynDinCiraqi.AlfiyyatSira.Shamela0023660-ara1'],
}
pathlib.Path('data/alfiyyat-al-sira.json').write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
print('bayts', len(out_bayts), 'sections', len(out_secs))
print('gaps', [s for s in out_secs if s['to'] < s['from']])
prev = 0
for s in out_secs:
    if s['from'] != prev + 1:
        print('GAP at', s)
    prev = s['to']
print('last', out_secs[-1], 'last bayt n', out_bayts[-1]['n'])
for s in out_secs[:4]: print(s)
print(out_bayts[0]); print(out_bayts[-1])
