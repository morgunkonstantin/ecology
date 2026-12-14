/* ЭкоСознание — общий скрипт для всех страниц.
   Всё написано защитно: если элемента на странице нет, блок просто не выполняется. */
(function () {
  'use strict';

  var reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ── 1. Выпадающие меню ─────────────────────────────────────────── */
  document.querySelectorAll('.g-drop-btn').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      var li = btn.closest('li');
      if (!li) return;
      var open = li.classList.toggle('g-drop-open');
      btn.setAttribute('aria-expanded', open);
      document.querySelectorAll('.g-drop-open').forEach(function (el) {
        if (el !== li) el.classList.remove('g-drop-open');
      });
    });
  });
  document.addEventListener('click', function () {
    document.querySelectorAll('.g-drop-open').forEach(function (el) {
      el.classList.remove('g-drop-open');
    });
  });

  /* ── 2. Бургер и полноэкранное меню ─────────────────────────────── */
  var burger = document.getElementById('gBurger');
  var overlay = document.getElementById('gOverlay');

  function closeOverlay() {
    if (!overlay) return;
    overlay.classList.remove('open');
    if (burger) {
      burger.classList.remove('open');
      burger.setAttribute('aria-expanded', 'false');
    }
    document.body.style.overflow = '';
  }

  if (burger && overlay) {
    burger.setAttribute('aria-expanded', 'false');
    burger.addEventListener('click', function () {
      var open = overlay.classList.toggle('open');
      burger.classList.toggle('open', open);
      burger.setAttribute('aria-expanded', String(open));
      document.body.style.overflow = open ? 'hidden' : '';
      if (open) {
        var first = overlay.querySelector('a[href]');
        if (first) first.focus();
      }
    });
    overlay.querySelectorAll('a[href]').forEach(function (a) {
      a.addEventListener('click', closeOverlay);
    });
  }

  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    document.querySelectorAll('.g-drop-open').forEach(function (el) {
      el.classList.remove('g-drop-open');
    });
    if (overlay && overlay.classList.contains('open')) {
      closeOverlay();
      if (burger) burger.focus();
    }
  });

  /* ── 3. Подсветка текущей страницы ──────────────────────────────── */
  var pg = location.pathname.split('/').pop() || 'index.html';

  document.querySelectorAll('.g-dd-link, .g-ov-link').forEach(function (a) {
    if (a.getAttribute('href') === pg) {
      a.classList.add('g-current');
      a.setAttribute('aria-current', 'page');
    }
  });

  document.querySelectorAll('.g-links > li > a').forEach(function (a) {
    var href = a.getAttribute('href') || '';
    var isFeed = href.indexOf('#latest') > -1 &&
                 (pg.indexOf('essay') === 0 || pg.indexOf('lab') === 0);
    if (href === pg || isFeed) {
      a.classList.add('g-active');
      if (href === pg) a.setAttribute('aria-current', 'page');
    }
  });

  if (pg.indexOf('section-') === 0) {
    var btn = document.querySelector('.g-drop-btn');
    if (btn) btn.classList.add('g-active');
  }

  /* ── 4. Появление блоков при прокрутке ──────────────────────────── */
  var revealables = document.querySelectorAll('.reveal');
  if (revealables.length) {
    if (reduced || !('IntersectionObserver' in window)) {
      revealables.forEach(function (el) { el.classList.add('visible'); });
    } else {
      var obs = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          if (e.isIntersecting) {
            e.target.classList.add('visible');
            obs.unobserve(e.target);
          }
        });
      }, { threshold: 0.06 });
      revealables.forEach(function (el) { obs.observe(el); });
    }
  }

  /* ── 5. Полоса прогресса чтения и оглавление ────────────────────── */
  var bar = document.getElementById('readingBar') || document.getElementById('rb');
  var tocLinks = document.querySelectorAll('.toc-bar a');
  var sections = document.querySelectorAll('section[id]');
  var ticking = false;

  function onScroll() {
    if (bar) {
      var h = document.documentElement;
      var range = h.scrollHeight - h.clientHeight;
      bar.style.width = (range > 0 ? (h.scrollTop / range) * 100 : 0) + '%';
    }
    if (tocLinks.length && sections.length) {
      var current = '';
      sections.forEach(function (s) {
        if (window.scrollY >= s.offsetTop - 120) current = s.id;
      });
      tocLinks.forEach(function (a) {
        a.classList.toggle('active', a.getAttribute('href') === '#' + current);
      });
    }
    ticking = false;
  }

  if (bar || (tocLinks.length && sections.length)) {
    window.addEventListener('scroll', function () {
      if (!ticking) { ticking = true; window.requestAnimationFrame(onScroll); }
    }, { passive: true });
    onScroll();
  }

  /* ── Отметка «прочитано» для троп чтения ───────────────────────────
     Материал считается прочитанным, если страницу пролистали дальше 60 %.
     Хранится только в браузере читателя (localStorage), никуда не отправляется. */
  (function () {
    var page = location.pathname.split('/').pop() || 'index.html';
    if (!/^(essay|lab|term|thing|place|number|revision|map)-/.test(page) && page !== 'revisions.html' && page !== 'method.html') return;
    var done = false;
    function check() {
      if (done) return;
      var h = document.documentElement, range = h.scrollHeight - h.clientHeight;
      if (range <= 0 || h.scrollTop / range < 0.6) return;
      done = true;
      try {
        var r = JSON.parse(localStorage.getItem('eco-read') || '{}');
        r[page] = Date.now();
        localStorage.setItem('eco-read', JSON.stringify(r));
      } catch (e) {}
      window.removeEventListener('scroll', check);
    }
    window.addEventListener('scroll', check, { passive: true });
  })();
})();

/* ── Самопроверка «Проверьте себя» (блоки из build/make_quiz.py) ───── */
(function () {
  var items = document.querySelectorAll('.qz');
  if (!items.length) return;
  var score = document.querySelector('.qz-score'), right = 0, answered = 0;
  Array.prototype.forEach.call(items, function (li) {
    var ok = +li.getAttribute('data-ok'), opts = li.querySelectorAll('.qz-o');
    Array.prototype.forEach.call(opts, function (b, i) {
      b.setAttribute('aria-pressed', 'false');
      b.addEventListener('click', function () {
        if (li.classList.contains('done')) return;
        li.classList.add('done');
        b.setAttribute('aria-pressed', 'true');
        opts[ok].classList.add('ok');
        if (i !== ok) b.classList.add('no'); else right++;
        answered++;
        Array.prototype.forEach.call(opts, function (o) { o.setAttribute('aria-disabled', 'true'); });
        if (score && answered === items.length)
          score.textContent = 'Верно ' + right + ' из ' + items.length + (right === items.length ? ' — отлично.' : '. Пояснения — под каждым вопросом.');
      });
    });
  });
})();

/* ── Фильтр по масштабу на странице раздела «Технологии» (build/make_tech_hub.py) ── */
(function () {
  var bar = document.querySelector('.th-filter');
  if (!bar) return;
  var btns = bar.querySelectorAll('.th-fb');
  var note = bar.querySelector('.th-filter-note');
  var NAMES = { home: 'дома', city: 'города', country: 'страны', planet: 'планеты' };
  function apply(sc) {
    btns.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-scale') === sc ? 'true' : 'false'); });
    var shown = 0;
    document.querySelectorAll('.th-dir').forEach(function (dir) {
      var vis = 0;
      dir.querySelectorAll('.th-card').forEach(function (c) {
        var ok = sc === 'all' || (' ' + c.getAttribute('data-scale') + ' ').indexOf(' ' + sc + ' ') >= 0;
        c.classList.toggle('th-off', !ok);
        if (ok) { vis++; if (!c.classList.contains('th-soon')) shown++; }
      });
      var empty = dir.querySelector('.th-empty');
      if (empty) empty.hidden = vis > 0;
    });
    note.textContent = sc === 'all' ? '' : 'Материалов в масштабе ' + NAMES[sc] + ': ' + shown + '. Пунктиром — темы, которые готовятся.';
    try { sessionStorage.setItem('eco-tech-scale', sc); } catch (e) {}
  }
  btns.forEach(function (b) {
    b.addEventListener('click', function () { apply(b.getAttribute('data-scale')); });
  });
  var saved = null;
  try { saved = sessionStorage.getItem('eco-tech-scale'); } catch (e) {}
  if (saved && bar.querySelector('.th-fb[data-scale="' + saved + '"]')) apply(saved);
})();

/* ── Тёмная тема: кнопка в шапке. Выбор хранится только в браузере (localStorage). ── */
(function () {
  var b = document.getElementById('gTheme');
  if (!b) return;
  var root = document.documentElement;
  function sync() {
    var dark = root.getAttribute('data-theme') === 'dark';
    b.setAttribute('aria-pressed', dark ? 'true' : 'false');
    var t = dark ? 'Светлая тема' : 'Тёмная тема';
    b.setAttribute('aria-label', t); b.setAttribute('title', t);
  }
  b.addEventListener('click', function () {
    var dark = root.getAttribute('data-theme') !== 'dark';
    if (dark) root.setAttribute('data-theme', 'dark'); else root.removeAttribute('data-theme');
    try { localStorage.setItem('eco-theme', dark ? 'dark' : 'light'); } catch (e) {}
    sync();
  });
  sync();
})();
