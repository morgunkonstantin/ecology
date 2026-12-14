/* Карта споров: тезисы и дуги согласия (зелёные) и спора (красные).
   Данные страница кладёт в window.ARGMAP до подключения этого файла:
   eras   — [[название, подпись], ...]
   topics — {ключ: 'Название темы'}
   groups — {label:'Традиция', list:[['all','Все'],['w','Запад'],...], of:{'метка':'ключ', '':'ключ по умолчанию'}}
   people — подпись в счётчике ('философов', 'мыслителей')
   P      — [[id, имя, годы, номер эпохи, [[тема, тезис], ...], метка], ...]
   L      — строки «тезис тезис +|-», где тезис = id + номер (kant3)
   window.ARGMAP_READ (необязательно) — {id: [[файл, заголовок], ...]}: «Читать на сайте»,
            пишется build/make_maplinks.py.
   Разметка: #pmap с #stats #eras #topics #trads #kinds #q #map #arcs #list #panel. */
(function () {
  var C = window.ARGMAP;
  if (!C) return;
  var root = document.getElementById('pmap');
  if (!root) return;
  var $ = function (id) { return document.getElementById(id); };
  var ERAS = C.eras, TOP = C.topics, G = C.groups || null;
  var T = {}, PH = {}, ORDER = [];
  C.P.forEach(function (r) {
    var id = r[0];
    PH[id] = { id: id, name: r[1], dates: r[2], era: r[3], reg: r[5] || '', ts: [] };
    r[4].forEach(function (x, i) {
      var t = { id: id + (i + 1), pid: id, n: i + 1, tp: x[0], tx: x[1] };
      T[t.id] = t; PH[id].ts.push(t.id); ORDER.push(t.id);
    });
  });
  var gof = function (pid) {
    if (!G) return 'all';
    var r = PH[pid].reg, m = G.of || {};
    return m[r] !== undefined ? m[r] : (m[''] !== undefined && !r ? m[''] : r);
  };
  var LINKS = [];
  C.L.trim().split('\n').forEach(function (s) {
    var a = s.trim().split(/\s+/);
    if (T[a[0]] && T[a[1]]) LINKS.push({ a: a[0], b: a[1], k: a[2] === '+' ? 'ag' : 'di' });
    else if (window.console) console.warn('argmap: bad link', s);
  });
  var ADJ = {};
  ORDER.forEach(function (id) { ADJ[id] = []; });
  LINKS.forEach(function (l) { ADJ[l.a].push(l); ADJ[l.b].push(l); });
  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  var nAg = LINKS.filter(function (l) { return l.k === 'ag'; }).length;
  $('stats').innerHTML = [[C.P.length, C.people || 'мыслителей', ''], [ORDER.length, 'тезисов', ''], [nAg, 'согласий', 'ag'], [LINKS.length - nAg, 'споров', 'di']]
    .map(function (x) { return '<div class="stat ' + x[2] + '"><b>' + x[0] + '</b><span>' + x[1] + '</span></div>'; }).join('');

  var st = { sel: {}, n: 0, mode: '', pid: '', hover: '', topic: 'all', kind: 'all', trad: 'all', q: '' };
  var chips = function (list, attr, first) {
    return list.map(function (x) { return '<button class="c' + (attr === 'kind' ? ' k-' + x[0] : '') + '" data-' + attr + '="' + esc(x[0]) + '"' + (first ? ' aria-pressed="' + (x[0] === 'all') + '"' : '') + '>' + esc(x[1]) + '</button>'; }).join('');
  };
  $('eras').insertAdjacentHTML('beforeend', chips(ERAS.map(function (e, i) { return [String(i), e[0]]; }), 'era', false));
  $('topics').insertAdjacentHTML('beforeend', chips([['all', 'Все']].concat(Object.keys(TOP).map(function (k) { return [k, TOP[k]]; })), 'topic', true));
  if (G) { $('trads').querySelector('span').textContent = G.label; $('trads').insertAdjacentHTML('beforeend', chips(G.list, 'trad', true)); }
  else $('trads').hidden = true;
  $('kinds').insertAdjacentHTML('beforeend', chips([['all', 'Все'], ['ag', 'Согласие'], ['di', 'Спор'], ['none', 'Скрыть']], 'kind', true));

  var html = '';
  ERAS.forEach(function (e, ei) {
    html += '<div class="era" id="era-' + ei + '"><div class="era-h">' + esc(e[0]) + '</div><span>' + esc(e[1]) + '</span></div>';
    C.P.filter(function (r) { return r[3] === ei; }).forEach(function (r) {
      var p = PH[r[0]];
      html += '<article class="ph" data-tr="' + esc(gof(p.id)) + '"><header><button class="pn" data-p="' + p.id + '">' + esc(p.name) + '</button><span class="pd">' + esc(p.dates) + '</span>' + (p.reg ? '<span class="reg">' + esc(p.reg) + '</span>' : '') + '</header><ol>' +
        p.ts.map(function (id) { var t = T[id], d = ADJ[id].length; return '<li><button class="t' + (d ? ' has' : '') + '" id="t-' + id + '" data-id="' + id + '"><span class="tx">' + esc(t.tx) + '</span><span class="tg">' + esc(TOP[t.tp] || '') + (d ? ' · ' + d : '') + '</span></button></li>'; }).join('') + '</ol></article>';
    });
  });
  $('list').innerHTML = html;
  var EL = {};
  ORDER.forEach(function (id) { EL[id] = $('t-' + id); });
  var svg = $('arcs'), map = $('map'), PATHS = [];

  function draw() {
    var mr = map.getBoundingClientRect(), gx = svg.clientWidth, Y = {};
    ORDER.forEach(function (id) { var r = EL[id].getBoundingClientRect(); Y[id] = r.top - mr.top + 16; });
    svg.innerHTML = LINKS.map(function (l) {
      var y1 = Y[l.a], y2 = Y[l.b];
      if (y1 > y2) { var z = y1; y1 = y2; y2 = z; }
      var dy = Math.max(y2 - y1, 2), rx = Math.min(gx - 6, 4 + Math.sqrt(dy) * (gx < 100 ? 2.2 : 5.5));
      return '<path class="' + l.k + '" d="M' + gx + ',' + y1.toFixed(1) + ' A' + rx.toFixed(1) + ',' + (dy / 2).toFixed(1) + ' 0 0 0 ' + gx + ',' + y2.toFixed(1) + '"/>';
    }).join('');
    PATHS = Array.prototype.slice.call(svg.children);
    apply();
  }
  function vis(id) {
    var t = T[id];
    if (st.trad !== 'all' && gof(t.pid) !== st.trad) return false;
    if (st.topic !== 'all' && t.tp !== st.topic) return false;
    if (st.q) return t.tx.toLowerCase().indexOf(st.q) > -1 || PH[t.pid].name.toLowerCase().indexOf(st.q) > -1;
    return true;
  }
  function focusSet() { if (st.hover) { var o = {}; o[st.hover] = 1; return o; } return st.sel; }
  function apply() {
    var f = focusSet(), fn = Object.keys(f).length, rel = {};
    Object.keys(f).forEach(function (id) {
      ADJ[id].forEach(function (l) { var o = l.a === id ? l.b : l.a; if (!f[o]) rel[o] = rel[o] && rel[o] !== l.k ? 'di' : l.k; });
    });
    ORDER.forEach(function (id) {
      var e = EL[id], on = !!f[id];
      e.classList.toggle('sel', on); e.classList.toggle('r-ag', rel[id] === 'ag'); e.classList.toggle('r-di', rel[id] === 'di');
      e.classList.toggle('dim', !vis(id) || (fn > 0 && !on && !rel[id]));
    });
    LINKS.forEach(function (l, i) {
      var p = PATHS[i]; if (!p) return;
      var touch = !!(f[l.a] || f[l.b]), kindOk = st.kind === 'all' || st.kind === l.k || (st.kind === 'none' && touch), show = kindOk && vis(l.a) && vis(l.b);
      p.classList.toggle('gone', !show); p.classList.toggle('on', show && touch); p.classList.toggle('off', show && fn > 0 && !touch);
    });
  }
  function other(l, own) { return l.a === own ? l.b : l.a; }
  function item(l, own, showOwn) {
    var t = T[other(l, own)], p = PH[t.pid];
    return '<button class="li" data-go="' + t.id + '"><b>' + esc(p.name) + ', ' + esc(p.dates) + '</b>' + esc(t.tx) + (showOwn ? '<small>к тезису: «' + esc(T[own].tx) + '»</small>' : '') + '</button>';
  }
  function panel() {
    var pn = $('panel'), ids = Object.keys(st.sel);
    document.body.classList.toggle('pm-open', ids.length > 0);
    if (!ids.length) {
      var top = ORDER.slice().sort(function (a, b) { return ADJ[b].length - ADJ[a].length; }).slice(0, 7);
      pn.classList.add('idle');
      pn.innerHTML = '<div class="ph3">Как читать карту</div><div class="legend"><span><i style="border-color:var(--ag)"></i>согласие, развитие</span><span><i style="border-color:var(--di)"></i>спор, критика</span></div><p>Каждая дуга соединяет два тезиса. Длинные дуги у левого края — диалоги через десятилетия и века. Нажмите на тезис или на имя.</p><div class="ph4">Самые обсуждаемые тезисы</div>' +
        top.map(function (id) { return '<button class="li" data-go="' + id + '"><b>' + esc(PH[T[id].pid].name) + ' · связей: ' + ADJ[id].length + '</b>' + esc(T[id].tx) + '</button>'; }).join('');
      return;
    }
    pn.classList.remove('idle');
    var head, ls = [];
    if (st.mode === 'p') {
      var p = PH[st.pid];
      head = '<button class="x" data-x>Закрыть</button><div class="ph3">' + esc(p.name) + '</div><div class="who">' + esc(p.dates) + ' · ' + esc(ERAS[p.era][0]) + ' · тезисов: ' + p.ts.length + '</div>';
      p.ts.forEach(function (id) { ADJ[id].forEach(function (l) { ls.push([l, id]); }); });
    } else {
      var id = ids[0], t = T[id], q = PH[t.pid];
      head = '<button class="x" data-x>Закрыть</button><div class="ph3">' + esc(q.name) + '</div><div class="who">' + esc(q.dates) + ' · ' + esc(TOP[t.tp] || '') + '</div><blockquote>' + esc(t.tx) + '</blockquote>';
      ADJ[id].forEach(function (l) { ls.push([l, id]); });
    }
    var grp = function (k) {
      var a = ls.filter(function (x) { return x[0].k === k; }).sort(function (x, y) { return ORDER.indexOf(other(x[0], x[1])) - ORDER.indexOf(other(y[0], y[1])); });
      return a.length ? '<div class="ph4 ' + k + '"><i></i>' + (k === 'ag' ? 'Согласие и развитие' : 'Спор и критика') + ' · ' + a.length + '</div>' + a.map(function (x) { return item(x[0], x[1], st.mode === 'p'); }).join('') : '';
    };
    var rd = (window.ARGMAP_READ || {})[st.mode === 'p' ? st.pid : T[ids[0]].pid];
    var read = rd && rd.length ? '<div class="ph4 rd"><i></i>Читать на сайте</div>' + rd.map(function (r) { return '<a class="li rd" href="' + esc(r[0]) + '">' + esc(r[1]) + '</a>'; }).join('') : '';
    pn.innerHTML = head + read + (ls.length ? grp('ag') + grp('di') : '<p>Для этого тезиса на карте пока нет связей.</p>');
  }
  var smooth = function () { return matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'; };
  function setHash(h) { try { history.replaceState(null, '', h || location.pathname + location.search); } catch (e) {} }
  function select(id, scroll) {
    st.mode = 't'; st.pid = ''; st.sel = {}; st.sel[id] = 1; st.hover = '';
    panel(); apply(); setHash('#t-' + id);
    if (scroll) EL[id].scrollIntoView({ block: 'center', behavior: smooth() });
  }
  function selectP(pid) {
    st.mode = 'p'; st.pid = pid; st.sel = {}; PH[pid].ts.forEach(function (id) { st.sel[id] = 1; }); st.hover = '';
    panel(); apply(); setHash('#p-' + pid);
  }
  function clear() { st.sel = {}; st.mode = ''; st.hover = ''; panel(); apply(); setHash(''); }
  function press(attr, el) { root.querySelectorAll('[data-' + attr + ']').forEach(function (b) { b.setAttribute('aria-pressed', b === el); }); }

  root.addEventListener('click', function (e) {
    var t = e.target.closest('[data-id],[data-go],[data-p],[data-x],[data-era],[data-topic],[data-kind],[data-trad]');
    if (!t) return;
    var d = t.dataset;
    if (d.id) { if (st.sel[d.id] && st.mode === 't') clear(); else select(d.id); }
    else if (d.go) select(d.go, true);
    else if (d.p) { if (st.mode === 'p' && st.pid === d.p) clear(); else selectP(d.p); }
    else if ('x' in d) clear();
    else if (d.era) $('era-' + d.era).scrollIntoView({ behavior: smooth() });
    else if (d.topic) { st.topic = d.topic; press('topic', t); apply(); }
    else if (d.trad) { st.trad = d.trad; press('trad', t); root.querySelectorAll('.ph').forEach(function (a) { a.hidden = st.trad !== 'all' && a.dataset.tr !== st.trad; }); draw(); }
    else if (d.kind) { st.kind = d.kind; press('kind', t); apply(); }
  });
  if (matchMedia('(hover: hover)').matches) {
    $('list').addEventListener('mouseover', function (e) { var t = e.target.closest('[data-id]'); if (t && st.hover !== t.dataset.id) { st.hover = t.dataset.id; apply(); } });
    $('list').addEventListener('mouseout', function (e) { if ((!e.relatedTarget || !e.relatedTarget.closest('[data-id]')) && st.hover) { st.hover = ''; apply(); } });
  }
  $('q').addEventListener('input', function (e) { st.q = e.target.value.trim().toLowerCase(); apply(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && Object.keys(st.sel).length) clear(); });
  if (window.ResizeObserver) {
    var ro = new ResizeObserver(function () { draw(); }); ro.observe(map);
    var bar = root.querySelector('.bar');
    var rb = new ResizeObserver(function () { root.style.setProperty('--bh', (getComputedStyle(bar).position === 'sticky' ? bar.offsetHeight + 62 : 62) + 'px'); }); rb.observe(bar);
  } else window.addEventListener('resize', draw);
  function route() {
    var h = location.hash.slice(1);
    if (h.indexOf('t-') === 0 && T[h.slice(2)]) select(h.slice(2), true);
    else if (h.indexOf('p-') === 0 && PH[h.slice(2)]) { selectP(h.slice(2)); EL[PH[h.slice(2)].ts[0]].scrollIntoView({ block: 'center' }); }
  }
  panel(); draw();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
  route();
  window.addEventListener('hashchange', route);
})();
