# -*- coding: utf-8 -*-
"""صفحات الطالب والألعاب التفاعلية — تتصل بباك-إند almustanir-api."""

API = "https://almustanir-api.mostanir.workers.dev"

STYLE = """
<style>
.st{--ok:#0d7a4f;--bad:#b3372c}
.st-wrap{max-width:820px;margin:0 auto;padding:26px 18px 40px}
.st-tabs{display:flex;gap:8px;margin:18px 0 14px;background:var(--cream-2);border:1px solid var(--line);border-radius:14px;padding:6px}
.st-tab{flex:1;border:0;background:transparent;font:inherit;font-weight:700;color:var(--muted);padding:10px;border-radius:10px;cursor:pointer}
.st-tab[aria-selected="true"]{background:#fff;color:var(--green);box-shadow:0 2px 10px rgba(8,48,31,.08)}
.st-card{background:#fff;border:1px solid var(--line);border-radius:var(--r);padding:20px;box-shadow:var(--shadow)}
.st-form{display:grid;gap:12px}
.st-lab{font-weight:700;font-size:15px;color:var(--green);margin-bottom:-4px}
.st-input{font:inherit;padding:12px 14px;border:1px solid var(--line);border-radius:12px;background:#fffdf6;width:100%}
.st-input:focus{outline:2px solid var(--gold);border-color:var(--gold)}
.st-btn{font:inherit;font-weight:800;padding:12px 18px;border-radius:12px;border:1px solid transparent;background:var(--green);color:#fff;cursor:pointer;text-decoration:none;display:inline-block}
.st-btn:hover{background:var(--green-600)}
.st-btn[disabled]{opacity:.55;cursor:default}
.st-btn.ghost{background:transparent;border-color:var(--line);color:var(--green)}
.st-btn.gold{background:var(--gold);color:#3a2f0a}
.st-msg{margin-top:10px;padding:10px 12px;border-radius:10px;font-size:15px;display:none}
.st-msg.err{display:block;background:#fdecea;color:var(--bad);border:1px solid #f5c6c1}
.st-msg.ok{display:block;background:#eaf6ef;color:var(--ok);border:1px solid #c3e6d3}
.st-note{font-size:14px;color:var(--muted);line-height:1.7}
.st-head{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.st-stats{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:16px 0}
.st-stat{background:var(--cream-2);border:1px solid var(--line);border-radius:14px;padding:12px;text-align:center}
.st-stat b{display:block;font-size:24px;color:var(--green)}
.st-stat span{font-size:13px;color:var(--muted)}
.st-row{display:flex;align-items:center;gap:10px;padding:10px 0;border-top:1px solid var(--line);font-size:15px}
.st-row:first-child{border-top:0}
.st-row .nm{flex:1}
.st-bar{height:8px;border-radius:999px;background:var(--cream-2);overflow:hidden;width:110px}
.st-bar i{display:block;height:100%;background:var(--green)}
.st-quiz{max-width:720px;margin:0 auto}
.st-top{display:flex;justify-content:space-between;align-items:center;gap:10px;font-size:14px;color:var(--muted);margin-bottom:10px}
.st-prog{height:8px;background:var(--cream-2);border-radius:999px;overflow:hidden;margin-bottom:16px}
.st-prog i{display:block;height:100%;background:var(--gold);transition:width .3s}
.st-q{font-family:"Amiri","Noto Naskh Arabic",serif;font-size:clamp(22px,5vw,30px);line-height:1.7;margin:0 0 18px;color:var(--green-900)}
.st-opts{display:grid;gap:10px}
.st-opt{font:inherit;text-align:right;padding:14px 16px;border-radius:14px;border:1px solid var(--line);background:#fff;cursor:pointer;font-weight:600}
.st-opt:hover:not([disabled]){border-color:var(--gold);background:#fffdf3}
.st-opt.ok{background:#eaf6ef;border-color:#7fc4a0;color:#0b5c3b}
.st-opt.no{background:#fdecea;border-color:#e5a49c;color:#8f2b22}
.st-why{margin-top:14px;padding:12px 14px;border-radius:12px;background:var(--cream-2);border:1px solid var(--line);font-size:15px}
.st-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px;margin-top:18px}
.st-gcard{background:#fff;border:1px solid var(--line);border-radius:var(--r);padding:16px;display:flex;flex-direction:column;gap:8px}
.st-gcard h3{margin:0;font-size:18px;color:var(--green)}
.st-gcard p{margin:0;font-size:14px;color:var(--muted);line-height:1.7;flex:1}
.st-final{text-align:center}
.st-final .big{font-size:52px;font-weight:900;color:var(--green);line-height:1.2}
@media(max-width:520px){.st-stats{gap:6px}.st-stat b{font-size:20px}.st-bar{width:70px}}
</style>
"""

COMMON_JS = """
<script>
const API = "%s";
const TK = "mtk";
function tok(){ try{ return localStorage.getItem(TK)||""; }catch(e){ return ""; } }
function setTok(t){ try{ t?localStorage.setItem(TK,t):localStorage.removeItem(TK); }catch(e){} }
async function call(path, opts){
  opts = opts || {};
  const h = { "content-type": "application/json" };
  if (tok()) h["authorization"] = "Bearer " + tok();
  const r = await fetch(API + path, { method: opts.method || "GET", headers: h, body: opts.body ? JSON.stringify(opts.body) : undefined });
  let d = {};
  try { d = await r.json(); } catch(e) {}
  if (r.status === 401 && tok()) { setTok(""); }
  return { ok: r.ok, status: r.status, d };
}
function ar(n){ return String(n).replace(/[0-9]/g, d => "٠١٢٣٤٥٦٧٨٩"[+d]); }
function msg(el, text, kind){ el.className = "st-msg " + (kind||"err"); el.textContent = text; el.style.display="block"; }
function hideMsg(el){ el.style.display="none"; }
</script>
""" % API


def students_page(esc):
    return f"""
{STYLE}
<div class="st"><div class="st-wrap">
  <h1>حساب الطالب</h1>
  <p class="lede">سجّل مرة واحدة بالاسم والسن ورقم الموبايل، وبعد كده تدخل بكود بيتبعت على بوت المستنير في تلجرام، وهيوصلك من المعلمة على الواتساب. تقدّمك ونتايج الألعاب بتتحفظ معاك.</p>

  <div id="guest">
    <div class="st-tabs" role="tablist">
      <button class="st-tab" id="tab-reg" role="tab" aria-selected="true" onclick="showTab('reg')">حساب جديد</button>
      <button class="st-tab" id="tab-log" role="tab" aria-selected="false" onclick="showTab('log')">تسجيل دخول</button>
    </div>

    <div class="st-card" id="pane-reg">
      <div class="st-form">
        <label class="st-lab" for="r-name">الاسم</label>
        <input class="st-input" id="r-name" autocomplete="name" placeholder="اكتب اسمك">
        <label class="st-lab" for="r-age">السن</label>
        <input class="st-input" id="r-age" inputmode="numeric" autocomplete="off" placeholder="مثال: 12">
        <label class="st-lab" for="r-phone">رقم الموبايل</label>
        <input class="st-input" id="r-phone" inputmode="tel" autocomplete="tel" placeholder="01xxxxxxxxx">
        <div class="st-tg">
          <span class="st-lab">هل عندك تلجرام؟</span>
          <div class="st-tg-opts" role="radiogroup" aria-label="هل عندك تلجرام؟">
            <button type="button" class="st-tg-opt" id="tg-yes" role="radio" aria-checked="false" onclick="setTg('yes')">أيوه</button>
            <button type="button" class="st-tg-opt" id="tg-no" role="radio" aria-checked="false" onclick="setTg('no')">لأ</button>
          </div>
          <p class="st-tg-hint" id="tg-hint" style="display:none"></p>
        </div>
        <button class="st-btn" id="r-go" onclick="doRegister()">إنشاء الحساب</button>
        <div class="st-msg" id="r-msg"></div>
        <p class="st-note">مش بنطلب إيميل ولا باسورد. البيانات اللي عندنا: الاسم والسن ورقم الموبايل بس.</p>
        <p class="st-note st-consent">بإنشاء الحساب أنت توافق على <a href="../privacy">سياسة الخصوصية</a>.</p>
      </div>
    </div>

    <div class="st-card" id="pane-log" style="display:none">
      <div class="st-form">
        <label class="st-lab" for="l-phone">رقم الموبايل</label>
        <input class="st-input" id="l-phone" inputmode="tel" autocomplete="tel" placeholder="01xxxxxxxxx">
        <button class="st-btn" id="l-go" onclick="doLogin()">ابعت الكود</button>
        <div class="st-msg" id="l-msg"></div>
      </div>
    </div>

    <div class="st-card" id="pane-code" style="display:none;margin-top:14px">
      <div class="st-form">
        <p class="st-note" id="code-hint">الكود اتبعت على بوت المستنير في تلجرام — هيوصلك من المعلمة على الواتساب.</p>
        <h3 style="margin:0 0 4px;font-size:18px;color:var(--green)">اكتب كود الدخول هنا</h3>
        <label class="st-lab" for="c-code">كود الدخول (٦ أرقام)</label>
        <input class="st-input" id="c-code" inputmode="numeric" maxlength="6" autocomplete="one-time-code" placeholder="------"
               oninput="this.value=this.value.replace(/[^0-9]/g,'').slice(0,6); if(this.value.length===6) doVerify();">
        <button class="st-btn" id="c-go" onclick="doVerify()">تأكيد الدخول</button>
        <div class="st-msg" id="c-msg"></div>
        <button class="st-btn ghost" onclick="resend()" style="justify-self:start">ابعت الكود تاني</button>
      </div>
    </div>
  </div>

  <div id="profile" style="display:none">
    <div class="st-card">
      <div class="st-head">
        <div><h2 id="p-name" style="margin:0">—</h2><div class="st-note" id="p-meta"></div></div>
        <button class="st-btn ghost" onclick="logout()">تسجيل خروج</button>
      </div>
      <div class="st-stats">
        <div class="st-stat"><b id="s-plays">0</b><span>جولة</span></div>
        <div class="st-stat"><b id="s-correct">0</b><span>إجابة صحيحة</span></div>
        <div class="st-stat"><b id="s-pct">—</b><span>نسبة الإجابات</span></div>
      </div>
      <h3 style="font-size:17px;margin:8px 0 4px">تقدّمك في كل لعبة</h3>
      <div id="p-games" class="st-note">لسه ما لعبتش أي لعبة. <a href="../games/">ابدأ من الألعاب</a>.</div>
      <h3 style="font-size:17px;margin:18px 0 4px">آخر الجولات</h3>
      <div id="p-recent" class="st-note">—</div>
    </div>
  </div>
</div></div>
{COMMON_JS}
<script>
const GAME_NAMES = {{
  "makharij": "مخارج الحروف", "makharij-khas": "المخارج الخاصة", "sifat": "صفات الحروف",
  "noon": "النون الساكنة والتنوين", "meem": "الميم الساكنة", "mudood": "المدود",
  "waqf": "الوقف والابتداء", "lam": "لام التعريف", "qalqala": "القلقلة والغنة"
}};
let pending = {{ phone: "", mode: "" }};
try {{ const _tg = localStorage.getItem("mtg"); if (_tg === "yes" || _tg === "no") setTg(_tg); }} catch(e) {{}}

function showTab(which){{
  document.getElementById("tab-reg").setAttribute("aria-selected", which === "reg");
  document.getElementById("tab-log").setAttribute("aria-selected", which === "log");
  document.getElementById("pane-reg").style.display = which === "reg" ? "" : "none";
  document.getElementById("pane-log").style.display = which === "log" ? "" : "none";
}}

let tgChoice = "";
const TG_MSG = {{
  yes: 'افتح بوت المستنير على تلجرام <bdi dir="ltr">@AlMustaneerBot</bdi> واضغط Start وابعت رقم الموبايل اللي سجلت بيه، والكود هيوصلك عليه.',
  no: "الكود هيوصلك من المعلمة على الواتساب."
}};
function setTg(v){{
  tgChoice = v;
  const y = document.getElementById("tg-yes"), n = document.getElementById("tg-no");
  y.setAttribute("aria-checked", v === "yes"); n.setAttribute("aria-checked", v === "no");
  y.classList.toggle("on", v === "yes"); n.classList.toggle("on", v === "no");
  const h = document.getElementById("tg-hint");
  h.innerHTML = TG_MSG[v] || ""; h.style.display = v ? "block" : "none";
  try {{ localStorage.setItem("mtg", v); }} catch(e) {{}}
}}

async function doRegister(){{
  const m = document.getElementById("r-msg");
  hideMsg(m);
  const name = document.getElementById("r-name").value.trim();
  const age = document.getElementById("r-age").value.trim();
  const phone = document.getElementById("r-phone").value.trim();
  if (!name || !age || !phone) return msg(m, "كمّل البيانات التلاتة.");
  if (!tgChoice) return msg(m, "قولّي الأول: هل عندك تلجرام؟ اختاري أيوه أو لأ.");
  const b = document.getElementById("r-go"); b.disabled = true; b.textContent = "لحظة…";
  const r = await call("/api/register", {{ method: "POST", body: {{ name: name, age: age, phone: phone, telegram: tgChoice === "yes" }} }});
  b.disabled = false; b.textContent = "إنشاء الحساب";
  if (!r.ok) return msg(m, r.d.error || "حصلت مشكلة، جرّب تاني.");
  pending = {{ phone: phone, mode: "reg" }};
  openCode("اتعمل حسابك. " + deliveryHint(r.d.sent));
}}

async function doLogin(){{
  const m = document.getElementById("l-msg");
  hideMsg(m);
  const phone = document.getElementById("l-phone").value.trim();
  if (!phone) return msg(m, "اكتب رقم الموبايل.");
  const b = document.getElementById("l-go"); b.disabled = true; b.textContent = "لحظة…";
  const r = await call("/api/otp", {{ method: "POST", body: {{ phone: phone }} }});
  b.disabled = false; b.textContent = "ابعت الكود";
  if (!r.ok) {{
    if (r.status === 404) {{
      msg(m, "الرقم ده مش مسجل عندنا. حوّلك على «حساب جديد» — اكتب اسمك وسنك واضغط إنشاء الحساب.");
      const rf = document.getElementById("r-phone");
      if (rf) rf.value = phone;
      setTimeout(function(){{ showTab("reg"); }}, 900);
      return;
    }}
    return msg(m, r.d.error || "حصلت مشكلة، جرّب تاني.");
  }}
  pending = {{ phone: phone, mode: "log" }};
  openCode(deliveryHint(r.d.sent));
}}

function deliveryHint(sent){{
  try {{
    const v = localStorage.getItem("mtg");
    if (v === "yes") return TG_MSG.yes;
    if (v === "no") return TG_MSG.no;
  }} catch(e) {{}}
  return "الكود اتبعت على بوت المستنير في تلجرام — هيوصلك من المعلمة على الواتساب.";
}}

function openCode(hint){{
  document.getElementById("pane-reg").style.display = "none";
  document.getElementById("pane-log").style.display = "none";
  document.querySelector(".st-tabs").style.display = "none";
  document.getElementById("pane-code").style.display = "";
  document.getElementById("code-hint").innerHTML = hint;
  const c = document.getElementById("c-code"); c.value = ""; c.focus();
  hideMsg(document.getElementById("c-msg"));
}}

async function resend(){{
  const m = document.getElementById("c-msg"); hideMsg(m);
  const r = await call("/api/otp", {{ method: "POST", body: {{ phone: pending.phone }} }});
  if (!r.ok) return msg(m, r.d.error || "حصلت مشكلة.");
  msg(m, deliveryHint(r.d.sent), "ok");
}}

async function doVerify(){{
  const m = document.getElementById("c-msg"); hideMsg(m);
  const code = document.getElementById("c-code").value.replace(/\\D/g, "");
  if (code.length !== 6) return msg(m, "الكود 6 أرقام.");
  const b = document.getElementById("c-go"); b.disabled = true; b.textContent = "بنتحقق…";
  const r = await call("/api/verify", {{ method: "POST", body: {{ phone: pending.phone, code: code }} }});
  b.disabled = false; b.textContent = "تأكيد الدخول";
  if (!r.ok) return msg(m, r.d.error || "الكود مش صح.");
  setTok(r.d.token);
  showProfile(r.d.student);
}}

function logout(){{
  call("/api/logout", {{ method: "POST" }});
  setTok("");
  location.reload();
}}

function showProfile(st){{
  if (!st) return;
  document.getElementById("guest").style.display = "none";
  document.getElementById("profile").style.display = "";
  document.getElementById("p-name").textContent = st.name;
  document.getElementById("p-meta").textContent = "السن: " + ar(st.age) + " · الموبايل: " + st.phone;
  const p = st.progress || {{ games: {{}}, recent: [], totals: {{ plays: 0, correct: 0, questions: 0 }} }};
  const t = p.totals || {{ plays: 0, correct: 0, questions: 0 }};
  document.getElementById("s-plays").textContent = ar(t.plays || 0);
  document.getElementById("s-correct").textContent = ar(t.correct || 0);
  document.getElementById("s-pct").textContent = t.questions ? ar(Math.round(t.correct * 100 / t.questions)) + "٪" : "—";
  const gk = Object.keys(p.games || {{}});
  document.getElementById("p-games").innerHTML = gk.length
    ? gk.map(function(k){{
        const g = p.games[k];
        const pct = g.questions ? Math.round(g.correct * 100 / g.questions) : 0;
        return '<div class="st-row"><span class="nm">' + (GAME_NAMES[k] || k) + '</span>' +
               '<span class="st-bar"><i style="width:' + pct + '%"></i></span>' +
               '<span>' + ar(pct) + '٪</span><span class="st-note">أحسن: ' + ar(g.best) + '</span></div>';
      }}).join("")
    : 'لسه ما لعبتش أي لعبة. <a href="../games/">ابدأ من الألعاب</a>.';
  const rec = (p.recent || []).slice(0, 8);
  document.getElementById("p-recent").innerHTML = rec.length
    ? rec.map(function(r){{ return '<div class="st-row"><span class="nm">' + (GAME_NAMES[r.game] || r.game) + '</span><span>' + ar(r.correct) + ' / ' + ar(r.total) + '</span></div>'; }}).join("")
    : "—";
}}

(async function(){{
  if (!tok()) return;
  const r = await call("/api/me");
  if (r.ok) showProfile(r.d.student);
  else setTok("");
}})();
</script>
"""


def games_page(esc):
    games = [
        ("makharij", "مخارج الحروف", "المخرج العام لكل حرف من المخارج الخمسة: الجوف والحلق واللسان والشفتان والخيشوم."),
        ("makharij-khas", "المخارج الخاصة", "المخرج الخاص داخل الحلق واللسان والشفتين، أدق من المخرج العام."),
        ("sifat", "صفات الحروف", "الهمس والجهر، الشدة والتوسط والرخاوة، الاستعلاء والإطباق، والصفات التي لا ضد لها."),
        ("noon", "النون الساكنة والتنوين", "الإظهار والإدغام والإقلاب والإخفاء، بحروف كل حكم وأمثلة من القرآن."),
        ("meem", "الميم الساكنة", "الإخفاء الشفوي والإدغام والإظهار الشفوي مع الأمثلة."),
        ("mudood", "المدود", "الطبيعي والمتصل والمنفصل والبدل والعارض للسكون واللازم، ومقادير المد."),
        ("waqf", "الوقف والابتداء", "علامات الوقف في المصحف ومعانيها، وأقسام الوقف."),
        ("lam", "لام التعريف", "اللام الشمسية والقمرية مع كل حروف الهجاء."),
        ("qalqala", "القلقلة والغنة", "حروف القلقلة ومقدار الغنة وأحكامها."),
    ]
    cards = "".join(
        '<div class="st-gcard"><h3>' + esc(t) + '</h3><p>' + esc(d) + '</p>'
        '<button class="st-btn" onclick="startGame(\'' + gid + '\',\'' + esc(t) + '\')">ابدأ اللعب</button></div>'
        for gid, t, d in games)
    return f"""
{STYLE}
<div class="st"><div class="st-wrap">
  <div id="hub">
    <h1>الاختبارات والألعاب</h1>
    <p class="lede">كل جولة بتجيبلك أسئلة مختلفة من بنك كبير، مش نفس الأسئلة كل مرة. عشرة أسئلة في الجولة، ونتيجتك بتتحفظ لو مسجّل دخول.</p>
    <div id="auth-note" class="st-note" style="margin:10px 0"></div>
    <div class="st-grid">{cards}</div>
    <div class="st-card" style="margin-top:18px">
      <h3 style="margin:0 0 6px;font-size:17px">لعبة السبورة</h3>
      <p class="st-note" style="margin:0 0 10px">لعبة مخارج الحروف على سبورة المستنير كمان، بنفس فكرتها: حرف وتختار مخرجه.</p>
      <a class="st-btn ghost" href="https://sb.mostanir.workers.dev/games-tajweed" target="_blank" rel="noopener noreferrer">افتح لعبة السبورة</a>
    </div>
  </div>

  <div id="quiz" class="st-quiz" style="display:none">
    <div class="st-top"><span id="q-title"></span><span id="q-count"></span></div>
    <div class="st-prog"><i id="q-bar" style="width:0%"></i></div>
    <div class="st-card">
      <p class="st-q" id="q-text"></p>
      <div class="st-opts" id="q-opts"></div>
      <div class="st-why" id="q-why" style="display:none"></div>
      <div style="margin-top:16px;display:flex;gap:10px;flex-wrap:wrap">
        <button class="st-btn" id="q-next" style="display:none" onclick="nextQ()">السؤال اللي بعده</button>
        <button class="st-btn ghost" onclick="quitGame()">رجوع للألعاب</button>
      </div>
    </div>
  </div>

  <div id="final" style="display:none">
    <div class="st-card st-final">
      <h2 id="f-title" style="margin:0 0 6px">خلصت الجولة</h2>
      <div class="big" id="f-score">0 / 10</div>
      <p id="f-note" class="st-note"></p>
      <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:14px">
        <button class="st-btn gold" onclick="startGame(S.game, S.title)">العب تاني</button>
        <button class="st-btn ghost" onclick="quitGame()">كل الألعاب</button>
        <a class="st-btn ghost" href="../students/" id="f-account" style="display:none">حسابي وتقدّمي</a>
      </div>
    </div>
  </div>
</div></div>
{COMMON_JS}
<script>
let S = {{ game: null, title: "", qs: [], i: 0, correct: 0, answered: false }};

async function startGame(id, title){{
  S = {{ game: id, title: title, qs: [], i: 0, correct: 0, answered: false }};
  document.getElementById("hub").style.display = "none";
  document.getElementById("final").style.display = "none";
  document.getElementById("quiz").style.display = "";
  document.getElementById("q-title").textContent = title;
  document.getElementById("q-count").textContent = "";
  document.getElementById("q-text").textContent = "بنجهّز الأسئلة…";
  document.getElementById("q-opts").innerHTML = "";
  document.getElementById("q-why").style.display = "none";
  document.getElementById("q-next").style.display = "none";
  const r = await call("/api/questions?game=" + encodeURIComponent(id) + "&n=50");
  if (!r.ok || !r.d.questions || !r.d.questions.length) {{
    document.getElementById("q-text").textContent = "مش قادرين نجيب الأسئلة دلوقتي. جرّب تاني بعد شوية.";
    return;
  }}
  // بنشيل أي سؤال متكرر بالنص، وبعدين نستبعد أسئلة الجولة اللي فاتت لنفس اللعبة
  const seen = {{}}; const uniq = [];
  r.d.questions.forEach(function(q){{ if (!seen[q.q]) {{ seen[q.q] = 1; uniq.push(q); }} }});
  let last = [];
  try {{ last = JSON.parse(localStorage.getItem("lastq:" + id) || "[]"); }} catch(e) {{ last = []; }}
  let fresh = uniq.filter(function(q){{ return last.indexOf(q.q) === -1; }});
  if (fresh.length < 10) fresh = uniq;
  for (let i = fresh.length - 1; i > 0; i--) {{
    const j = Math.floor(Math.random() * (i + 1));
    const t = fresh[i]; fresh[i] = fresh[j]; fresh[j] = t;
  }}
  S.qs = fresh.slice(0, 10);
  try {{ localStorage.setItem("lastq:" + id, JSON.stringify(S.qs.map(function(q){{ return q.q; }}))); }} catch(e) {{}}
  renderQ();
}}

function renderQ(){{
  const q = S.qs[S.i];
  S.answered = false;
  document.getElementById("q-count").textContent = "سؤال " + ar(S.i + 1) + " من " + ar(S.qs.length);
  document.getElementById("q-bar").style.width = Math.round(S.i * 100 / S.qs.length) + "%";
  document.getElementById("q-text").textContent = q.q;
  document.getElementById("q-why").style.display = "none";
  document.getElementById("q-next").style.display = "none";
  const box = document.getElementById("q-opts");
  box.innerHTML = "";
  q.opts.forEach(function(o, idx){{
    const b = document.createElement("button");
    b.className = "st-opt";
    b.textContent = o;
    b.onclick = function(){{ pick(idx, b); }};
    box.appendChild(b);
  }});
}}

function pick(idx, btn){{
  if (S.answered) return;
  S.answered = true;
  const q = S.qs[S.i];
  const btns = Array.prototype.slice.call(document.querySelectorAll("#q-opts .st-opt"));
  btns.forEach(function(b, i){{
    b.disabled = true;
    if (i === q.a) b.classList.add("ok");
  }});
  if (idx === q.a) S.correct++;
  else btn.classList.add("no");
  const why = document.getElementById("q-why");
  why.textContent = (idx === q.a ? "صح. " : "الإجابة الصح: " + q.opts[q.a] + ". ") + (q.why || "");
  why.style.display = "";
  const nx = document.getElementById("q-next");
  nx.style.display = "";
  nx.textContent = (S.i + 1 < S.qs.length) ? "السؤال اللي بعده" : "شوف النتيجة";
}}

function nextQ(){{
  S.i++;
  if (S.i >= S.qs.length) return finish();
  renderQ();
}}

async function finish(){{
  document.getElementById("quiz").style.display = "none";
  document.getElementById("final").style.display = "";
  document.getElementById("f-score").textContent = ar(S.correct) + " / " + ar(S.qs.length);
  document.getElementById("f-title").textContent = S.title;
  const pct = Math.round(S.correct * 100 / S.qs.length);
  let note = pct >= 90 ? "ماشاء الله، ممتاز." : pct >= 70 ? "كويس، كمّل مراجعة الباقي." : "راجع الدرس وجرّب تاني.";
  if (tok()) {{
    const r = await call("/api/result", {{ method: "POST", body: {{ game: S.game, correct: S.correct, total: S.qs.length }} }});
    if (r.ok) {{ note += " ونتيجتك اتحفظت في حسابك."; document.getElementById("f-account").style.display = ""; }}
    else note += " (سجّل دخول عشان نتحفظ نتيجتك).";
  }} else {{
    note += " سجّل دخول عشان نتحفظ نتيجتك وتقدّمك.";
  }}
  document.getElementById("f-note").textContent = note;
}}

function quitGame(){{
  document.getElementById("quiz").style.display = "none";
  document.getElementById("final").style.display = "none";
  document.getElementById("hub").style.display = "";
}}

(async function(){{
  const note = document.getElementById("auth-note");
  if (!tok()) {{
    note.innerHTML = 'مش مسجّل دخول، فنتايجك مش هتتحفظ. <a href="../students/">اعمل حساب</a> في نص دقيقة.';
    return;
  }}
  const r = await call("/api/me");
  if (r.ok) note.textContent = "مسجّل دخول: " + r.d.student.name + " — كل نتيجة بتتحفظ في حسابك.";
  else note.innerHTML = 'مش مسجّل دخول. <a href="../students/">سجّل دخول</a> عشان نتحفظ نتيجتك.';
}})();
</script>
"""
