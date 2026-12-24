/* قارئ المصحف: صفحة كاملة لكل صفحة مصحف، بتقسيم الرواية نفسها. لا حركة على النص. */
(function () {
  var root = document.getElementById('qread');
  if (!root) return;

  var RIWAYAT = {
    hafs:   { label: 'حفص عن عاصم',  font: "'QPC Hafs', 'Amiri', serif" },
    shouba: { label: 'شعبة عن عاصم', font: "'QPC Shouba', 'Amiri', serif" },
    qaloon: { label: 'قالون عن نافع', font: "'QPC Qaloon', 'Amiri', serif" },
    warsh:  { label: 'ورش عن نافع',  font: "'QPC Warsh', 'Amiri', serif" }
  };

  var state = { r: 'hafs', p: 1, size: 32, tj: false };
  var meta = null;      // صفحات الرواية الحالية
  var idx = null;       // فهرس السور
  var juzCache = {};

  function ar(n) { return String(n).replace(/[0-9]/g, function (d) { return '٠١٢٣٤٥٦٧٨٩'[+d]; }); }


  var TJ_LEGEND = '<div class="tjkey">' +
    '<span><i style="background:#1b7f3b"></i>غنة</span>' +
    '<span><i style="background:#7b3fa0"></i>إدغام</span>' +
    '<span><i style="background:#1565c0"></i>إخفاء</span>' +
    '<span><i style="background:#c2185b"></i>إقلاب</span>' +
    '<span><i style="background:#e65100"></i>قلقلة</span>' +
    '<span><i style="background:#8e0000"></i>مد لازم</span>' +
    '<span><i style="background:#d32f2f"></i>مد واجب</span>' +
    '<span><i style="background:#00838f"></i>مد طبيعي</span>' +
    '<span><i style="background:#f9a825"></i>مد جائز</span>' +
    '<span><i style="background:#757575"></i>حرف لا يُنطق</span>' +
    '</div>';

  var elBody = document.getElementById('qbody');
  var elHead = document.getElementById('qhead');
  var elFoot = document.getElementById('qfoot');
  var elPage = document.getElementById('qpage');
  var elSurah = document.getElementById('qsurah');
  var elJuz = document.getElementById('qjuz');

  function readUrl() {
    try {
      var u = new URL(location.href);
      var r = u.searchParams.get('r'), p = parseInt(u.searchParams.get('p'), 10);
      if (RIWAYAT[r]) state.r = r;
      if (p >= 1 && p <= 604) state.p = p;
      if (u.searchParams.get('tj') === '1') state.tj = true;
    } catch (e) {}
    try {
      var z = parseInt(localStorage.getItem('q-size'), 10);
      if (z >= 20 && z <= 72) state.size = z;
    } catch (e) {}
  }

  function writeUrl() {
    try {
      var u = new URL(location.href);
      u.searchParams.set('r', state.r);
      u.searchParams.set('p', state.p);
      history.replaceState(null, '', u.toString());
    } catch (e) {}
  }

  function get(url) {
    return fetch(url, { credentials: 'same-origin' }).then(function (r) {
      if (!r.ok) throw new Error(r.status);
      return r.json();
    });
  }

  function juzOf(p) {
    if (!meta) return 1;
    for (var i = 0; i < meta.length; i++) if (meta[i].p === p) return meta[i].juz;
    return 1;
  }

  function paintPills() {
    var elTj = document.getElementById('qtj');
  if (elTj && state.tj) { elTj.classList.add('on'); elTj.setAttribute('aria-pressed', 'true'); }
  if (elTj) elTj.addEventListener('click', function () {
    state.tj = !state.tj;
    elTj.classList.toggle('on', state.tj);
    elTj.setAttribute('aria-pressed', state.tj ? 'true' : 'false');
    juzCache = {};
    render();
  });

  [].forEach.call(document.querySelectorAll('.rpill'), function (b) {
      var on = b.getAttribute('data-r') === state.r;
      b.classList.toggle('on', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    root.style.setProperty('--qfs', state.size + 'px');
    elBody.style.fontFamily = RIWAYAT[state.r].font;
  }

  function fillSelects() {
    elSurah.innerHTML = '';
    idx.forEach(function (o) {
      var op = document.createElement('option');
      op.value = o.n; op.textContent = ar(o.n) + ' · ' + o.name;
      elSurah.appendChild(op);
    });
    elJuz.innerHTML = '';
    for (var j = 1; j <= 30; j++) {
      var op = document.createElement('option');
      op.value = j; op.textContent = 'الجزء ' + ar(j);
      elJuz.appendChild(op);
    }
  }

  function loadRiwaya(cb) {
    var r = state.r;
    Promise.all([get('../../assets/quran/' + r + '/pages.json'),
                 get('../../assets/quran/' + r + '/index.json')]).then(function (res) {
      if (state.r !== r) return;
      meta = res[0]; idx = res[1]; juzCache = {};
      if (state.p > meta.length) state.p = meta.length;
      fillSelects();
      cb();
    }).catch(function () {
      elBody.innerHTML = '<span class="qload">تعذّر تحميل النص. تأكد من الاتصال ثم أعد المحاولة.</span>';
    });
  }

  function render() {
    var r = state.r, p = state.p, j = juzOf(p);
    elSurah.value = '';
    elJuz.value = String(j);
    var cur = null;
    for (var i = 0; i < idx.length; i++) if (idx[i].page <= p) cur = idx[i];
    if (cur) elSurah.value = String(cur.n);
    elPage.value = String(p);
    elBody.setAttribute('aria-busy', 'true');
    var tjOn = state.tj && r === 'hafs';
    var key = r + ':j' + j + (tjOn ? ':tj' : '');
    var url = tjOn ? '../../assets/quran-tajweed/hafs/j' + j + '.json'
                   : '../../assets/quran/' + r + '/j' + j + '.json';
    var pr = juzCache[key] ? Promise.resolve(juzCache[key])
      : get(url).then(function (d) { juzCache[key] = d; return d; });
    pr.then(function (d) {
      if (state.r !== r || state.p !== p) return;
      var pg = null;
      d.pages.forEach(function (x) { if (x.p === p) pg = x; });
      if (!pg) throw new Error('page');
      var names = pg.surahs.map(function (s) { return 'سورة ' + s.name; }).join(' · ');
      elHead.innerHTML = '<span class="qsn">' + names + '</span><span class="qjz">الجزء ' + ar(pg.juz) + '</span>';
      var out = [], lastS = null, multi = pg.surahs.length > 1;
      pg.ayat.forEach(function (a) {
        if (a.s !== lastS) {
          if (lastS !== null) out.push('<span class="qsep"></span>');
          if (multi) out.push('<span class="qsname">' + (idx[a.s - 1] ? idx[a.s - 1].name : '') + '</span>');
          lastS = a.s;
        }
        out.push('<span class="ayah">' + a.t + ' <span class="an">' + ar(a.n) + '</span></span>');
      });
      var note = (r === 'hafs') ? '' : ('<div class="tjnote"><i></i>العلامات الملوّنة في الصفحة هي علامات رواية ' + RIWAYAT[r].label + ' (الإمالة والتسهيل والنقل والتقليل) مأخوذة من نص الرواية نفسها.</div>');
      elBody.innerHTML = out.join(' ') + (tjOn ? TJ_LEGEND : '') + note;
      elBody.setAttribute('aria-busy', 'false');
      elFoot.textContent = 'صفحة ' + ar(p) + ' من ' + ar(meta.length);
      document.getElementById('qprev').disabled = p <= 1;
      document.getElementById('qnext').disabled = p >= meta.length;
      writeUrl();
    }).catch(function () {
      elBody.innerHTML = '<span class="qload">تعذّر تحميل الصفحة.</span>';
    });
  }

  function go(p) {
    if (!meta) return;
    state.p = Math.min(meta.length, Math.max(1, p));
    render();
  }

  [].forEach.call(document.querySelectorAll('.rpill'), function (b) {
    b.addEventListener('click', function () {
      state.r = b.getAttribute('data-r');
      state.p = 1;
      paintPills();
      loadRiwaya(render);
    });
  });

  document.getElementById('qprev').addEventListener('click', function () { go(state.p - 1); });
  document.getElementById('qnext').addEventListener('click', function () { go(state.p + 1); });

  elSurah.addEventListener('change', function () {
    var n = parseInt(elSurah.value, 10);
    if (!n || !idx) return;
    go(idx[n - 1].page);
  });

  elJuz.addEventListener('change', function () {
    var j = parseInt(elJuz.value, 10);
    if (!meta) return;
    for (var i = 0; i < meta.length; i++) if (meta[i].juz === j) { go(meta[i].p); return; }
  });

  elPage.addEventListener('change', function () {
    var p = parseInt(elPage.value, 10);
    if (p) go(p);
  });

  function setSize(v) {
    state.size = Math.min(72, Math.max(20, v));
    try { localStorage.setItem('q-size', state.size); } catch (e) {}
    root.style.setProperty('--qfs', state.size + 'px');
  }
  document.getElementById('qzin').addEventListener('click', function () { setSize(state.size + 2); });
  document.getElementById('qzout').addEventListener('click', function () { setSize(state.size - 2); });

  readUrl();
  paintPills();
  loadRiwaya(render);
})();
