# -*- coding: utf-8 -*-
"""عارض صفحات المصحف المصورة: صفحة واحدة بكامل العرض، تنقّل فوق وتحت،
انتقال بالسورة/الجزء/رقم الصفحة، وبحث في نص الرواية يوصل لصفحة المصحف."""
import json
import re
import unicodedata

AR = "٠١٢٣٤٥٦٧٨٩"

_MARKS = re.compile(
    "[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u08d3-\u08ff\u0640"
    "\u200c\u200d\u200e\u200f\ufe00-\ufe0f]")


def norm(t):
    t = unicodedata.normalize("NFC", t or "")
    t = _MARKS.sub("", t)
    t = re.sub(r"[\u0660-\u0669\u06f0-\u06f9]", " ", t)
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ٱ", "ا"), ("ى", "ي"), ("ئ", "ي"), ("ؤ", "و")):
        t = t.replace(a, b)
    t = re.sub(r"[^\u0621-\u064a\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def to_ar(n):
    return str(n).translate(str.maketrans("0123456789", AR))


def index(rows):
    """(surahs, juzs, search rows) من آيات الرواية"""
    surahs, juzs, out = {}, {}, []
    for r in rows:
        s, a = int(r["sura_no"]), int(r["aya_no"])
        p = int(re.match(r"\s*(\d+)", str(r["page"])).group(1))
        nm = (r.get("sura_name_ar") or "").strip()
        if s not in surahs:
            surahs[s] = {"n": s, "name": nm, "p": p}
        j = int(r["jozz"])
        if j not in juzs or p < juzs[j]:
            juzs[j] = p
        raw = re.sub(r"[\u00a0\u0660-\u0669]+\s*$", "", (r.get("aya_text") or "")).strip()
        out.append([s, a, p, raw])
    return ([surahs[k] for k in sorted(surahs)],
            [{"n": k, "p": juzs[k]} for k in sorted(juzs)],
            out)


CSS = """
<style>
.qpv{--qline:var(--line,#e3dccd)}
.qpbar2{display:flex;gap:10px;align-items:center;flex-wrap:wrap;justify-content:center;
  background:#fff;border:1px solid var(--qline);border-radius:16px;padding:10px 12px;margin:0 0 12px}
.qpbar2 select,.qpbar2 input{font:600 14px "Cairo",sans-serif;padding:8px 10px;border:1px solid var(--qline);
  border-radius:10px;background:#fff;color:inherit;max-width:100%}
.qpbar2 input{width:5.2em;text-align:center}
.qpbar2 button{font:600 14px "Cairo",sans-serif;padding:9px 14px;border-radius:11px;
  border:1px solid var(--qline);background:#fff;color:inherit;cursor:pointer}
.qpbar2 button.pri{background:var(--green,#0d4836);color:#fff;border-color:transparent}
.qpbar2 button:disabled{opacity:.4;cursor:default}
.qpc{font:700 14px "Cairo",sans-serif;min-width:5.4em;text-align:center;letter-spacing:.02em}
.qpsheet{background:#fff;border:1px solid var(--qline);border-radius:16px;padding:10px;box-shadow:0 1px 6px rgba(0,0,0,.08)}
.qpsheet img{display:block;width:100%;height:auto;border-radius:10px}
.qpsheet img.load{opacity:.35;transition:opacity .18s}
.qpbtm{margin-top:12px}
.qpsearch{margin:18px 0 0}
.qpsearch form{display:flex;gap:8px;flex-wrap:wrap}
.qpsearch input{flex:1 1 240px;font:500 15px "Cairo",sans-serif;padding:11px 13px;border:1px solid var(--qline);
  border-radius:12px;background:#fff;color:inherit}
.qpres{margin:12px 0 0;padding:0;list-style:none;display:grid;gap:8px}
.qpres li{background:#fff;border:1px solid var(--qline);border-radius:12px;padding:10px 12px}
.qpres a{display:block;color:inherit;text-decoration:none}
.qpres .hd{font:700 13px "Cairo",sans-serif;opacity:.75;margin-bottom:4px}
.qpres .tx{font-family:"Amiri",serif;font-size:1.12em;line-height:1.9}
.qpnote{font:600 13px "Cairo",sans-serif;opacity:.7;margin:8px 0 0}
@media(max-width:600px){.qpbar2{gap:6px;padding:8px}.qpbar2 button{padding:8px 10px}.qpbar2 select{flex:1 1 40%}}
</style>
"""

JS = r"""
<script>
(function(){
  var root=document.getElementById('qpv'); if(!root) return;
  var cnt=+root.dataset.total, base=root.dataset.base, suf=root.dataset.suffix||'',
      padw=+root.dataset.pad||3,
      off=+root.dataset.offset||0, fb=root.dataset.fallback||'', rw=root.dataset.rw;
  var img=document.getElementById('qpimg');
  var cs=[].slice.call(document.querySelectorAll('.qpc'));
  var ps=[].slice.call(document.querySelectorAll('.qpprev')), ns=[].slice.call(document.querySelectorAll('.qpnext'));
  var inp=document.getElementById('qppage'), form=document.getElementById('qpjump');
  var su=document.getElementById('qpsurah'), jz=document.getElementById('qpjuz');
  var res=document.getElementById('qpres'), qf=document.getElementById('qpsearchform'),
      q=document.getElementById('qpq'), note=document.getElementById('qpnote');
  function ar(n){return String(n).replace(/[0-9]/g,function(d){return '٠١٢٣٤٥٦٧٨٩'[+d];});}
  function pad(n,w){n=String(n);while(n.length<w)n='0'+n;return n;}
  var cur=1, loaded={}, timer=null;
  function url(p){
    var n=p+off;
    if(base.indexOf('%s')>-1) return base.replace('%s', pad(n,padw))+suf;
    return base+pad(n,padw)+suf;
  }
  function fburl(p){
    if(!fb) return '';
    return fb.replace('%03d', pad(p,3));
  }
  function paint(p){
    p=Math.max(1,Math.min(cnt,p));
    cur=p;
    var u=url(p);
    img.classList.add('load');
    img.onerror=function(){ var f=fburl(p); if(f&&img.src.indexOf(f)<0){ img.onerror=null; img.src=f; } };
    img.src=u;
    if(timer) clearTimeout(timer);
    timer=setTimeout(function(){
      if(img.naturalWidth===0){ var f=fburl(cur); if(f&&img.src.indexOf(f)<0){ img.onerror=null; img.src=f; } }
    },7000);
    img.alt='صفحة '+ar(p)+' من '+root.dataset.short;
    cs.forEach(function(e){e.textContent=ar(p)+' / '+ar(cnt);});
    ps.forEach(function(b){b.disabled=(p<=1);});
    ns.forEach(function(b){b.disabled=(p>=cnt);});
    if(inp) inp.value=p;
    // preload
    [p+1,p-1].forEach(function(x){ if(x>=1&&x<=cnt&&!loaded[x]){ var i=new Image(); i.src=url(x); loaded[x]=1; } });
    if(history.replaceState) history.replaceState(null,'','?p='+p);
  }
  img.addEventListener('load',function(){ if(timer) clearTimeout(timer); img.classList.remove('load'); });
  ps.forEach(function(b){b.addEventListener('click',function(){paint(cur-1);});});
  ns.forEach(function(b){b.addEventListener('click',function(){paint(cur+1);});});
  if(form){form.addEventListener('submit',function(e){e.preventDefault();paint(+inp.value||cur);inp.blur();});}
  if(su){su.addEventListener('change',function(){ if(su.value) paint(+su.value); });}
  if(jz){jz.addEventListener('change',function(){ if(jz.value) paint(+jz.value); });}
  document.addEventListener('keydown',function(e){
    if(e.target&&/INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) return;
    if(e.key==='ArrowLeft') paint(cur+1);
    else if(e.key==='ArrowRight') paint(cur-1);
  });
  var tx=0;
  root.addEventListener('touchstart',function(e){tx=e.touches[0].clientX;},{passive:true});
  root.addEventListener('touchend',function(e){
    var dx=e.changedTouches[0].clientX-tx;
    if(Math.abs(dx)>60){ paint(dx>0?cur-1:cur+1); }
  },{passive:true});
  var idx=null, ready=false;
  var MARKS=/[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u08d3-\u08ff\u0640\u200c\u200d\u200e\u200f\ufe00-\ufe0f]/g;
  function norm(t){
    t=(t||'').replace(MARKS,'')
      .replace(/[أإآٱ]/g,'ا').replace(/[ىئ]/g,'ي').replace(/ؤ/g,'و')
      .replace(/[^\u0621-\u064a\s]/g,' ');
    return t.replace(/\s+/g,' ').trim();
  }
  function load(cb){
    if(ready) return cb();
    fetch('../quran-text/'+rw+'.json',{credentials:'omit'}).then(function(r){return r.json();})
      .then(function(d){idx=d;ready=true;cb();}).catch(function(){note.textContent='تعذّر تحميل فهرس البحث.';});
  }
  if(qf){qf.addEventListener('submit',function(e){
    e.preventDefault();
    var term=(q.value||'').trim();
    if(term.length<2){note.textContent='اكتب كلمتين على الأقل.';return;}
    note.textContent='جارٍ البحث…';
    load(function(){
      var nq=norm(term), hits=[], seen={};
      for(var k=0;k<idx.rows.length;k++){
        var r=idx.rows[k];
        if(!r[4]) r[4]=norm(r[3]);
        if(r[4].indexOf(nq)>-1){
          var key=r[0]+':'+r[1]; if(seen[key]) continue; seen[key]=1;
          hits.push(r); if(hits.length>=40) break;
        }
      }
      res.innerHTML='';
      if(!hits.length){note.textContent='مفيش نتيجة للكلمة دي.';return;}
      note.textContent='النتائج: '+ar(hits.length);
      hits.forEach(function(r){
        var li=document.createElement('li'), a=document.createElement('a');
        a.href='?p='+r[2];
        a.innerHTML='<span class="hd">'+idx.sura[r[0]-1]+' — آية '+ar(r[1])+' — صفحة '+ar(r[2])+'</span>'+
                    '<span class="tx">'+r[3]+'</span>';
        a.addEventListener('click',function(ev){ev.preventDefault();paint(r[2]);
          root.scrollIntoView({behavior:'smooth',block:'start'});});
        li.appendChild(a); res.appendChild(li);
      });
    });
  });}
  var st=parseInt((location.search.match(/[?&]p=(\d+)/)||[])[1],10);
  paint(st||1);
})();
</script>
"""


def body(rw, cfg, surahs, juzs):
    cnt = cfg["count"]
    su_opts = "".join(
        f'<option value="{s["p"]}">{s["n"]}. {s["name"]}</option>' for s in surahs)
    jz_opts = "".join(f'<option value="{j["p"]}">الجزء {to_ar(j["n"])}</option>' for j in juzs)
    bar = (f'<div class="qpbar2">'
           f'<select id="qpsurah" aria-label="اختيار السورة"><option value="">السورة…</option>{su_opts}</select>'
           f'<select id="qpjuz" aria-label="اختيار الجزء"><option value="">الجزء…</option>{jz_opts}</select>'
           f'<form id="qpjump" style="display:flex;gap:6px;align-items:center;margin:0">'
           f'<label for="qppage" style="font:600 13px Cairo,sans-serif;opacity:.7">اذهب إلى صفحة</label>'
           f'<input id="qppage" type="number" min="1" max="{cnt}" inputmode="numeric" value="1">'
           f'<button class="pri" type="submit">اذهب</button></form>'
           f'<button class="qpprev" type="button">السابق</button>'
           f'<span class="qpc"></span>'
           f'<button class="qpnext" type="button">التالي</button>'
           f'</div>')
    btm = (f'<div class="qpbar2 qpbtm">'
           f'<button class="qpprev" type="button">السابق</button>'
           f'<span class="qpc"></span>'
           f'<button class="qpnext" type="button">التالي</button>'
           f'<button type="button" onclick="var i=document.getElementById(\'qppage\');'
           f'if(i){{i.focus();i.select();}}">انتقل إلى صفحة</button>'
           f'</div>')
    search = ('<div class="qpsearch"><form id="qpsearchform">'
              '<input id="qpq" type="search" placeholder="ابحث بكلمة أو جزء من آية في الرواية" aria-label="بحث">'
              '<button class="pri" type="submit">بحث</button></form>'
              '<p class="qpnote" id="qpnote">البحث بيشتغل على نص الرواية، والنتيجة بتفتح صفحة المصحف.</p>'
              '<ul class="qpres" id="qpres"></ul></div>')
    return (f'<div class="wrap qpv" id="qpv" data-total="{cnt}" data-rw="{rw}" '
            f'data-short="{cfg["short"]}" data-base="{cfg.get("img_base","")}" '
            f'data-suffix="{cfg.get("img_suffix","")}" data-offset="{cfg.get("offset",0)}" '
            f'data-fallback="{cfg.get("fallback","")}" data-pad="{cfg.get("pad",3)}" style="padding:6px 0 46px">'
            f'{bar}'
            f'<div class="qpsheet"><img id="qpimg" src="" alt="" loading="eager" decoding="async"></div>'
            f'{btm}{search}</div>')


def text_index(rw, rows):
    surahs, juzs, srows = index(rows)
    surah_names = [s["name"] for s in surahs]
    payload = {"sura": surah_names, "rows": srows}
    # دالة التطبيع لازم تكون في الجافاسكريبت كمان
    payload_js = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    return surahs, juzs, payload_js
