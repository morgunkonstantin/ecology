#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ЭкоСознание — карта понятий глоссария (glossary.html).

Для каждого из понятий глоссария скрипт находит материалы сайта, где оно
упоминается (по основам слов из таблицы FORMS), и строит связи: два понятия
связаны, если встречаются в одних и тех же материалах.

На странице глоссария появляются:
  • схема «Карта понятий» над карточками (блок ECO:MANAGED:glgraph);
  • в каждой карточке — «Где на сайте» и «Связано с» (блок ECO:MANAGED:termrel).

Запуск из корня сайта:   python3 build/make_glossary_graph.py
"""

import glob
import json
import math
import os
import re
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
META = json.load(open("build/pages.json", encoding="utf-8"))
MARK = "ECO:MANAGED"
CONTENT = ("essay-", "lab-", "term-", "thing-", "place-", "number-", "revision-", "section-")
MAX_WHERE, MAX_NEAR = 4, 4

# slug -> регулярное выражение (без учёта регистра) для упоминаний.
FORMS = {
    "aleteyya": r"алетей",
    "biofiliya": r"биофили",
    "vernakulyarnaya-arhitektura": r"вернакуляр",
    "voploschennoe-poznanie": r"воплощённ\w* познани|embodied cognition",
    "giperobekt": r"гиперобъект",
    "degrowth": r"degrowth|декост|дегроус|антирост",
    "doughnut-economics": r"doughnut|экономик\w* бублика|«бублик",
    "decentralizovannyy-razum": r"децентрализованн\w* разум",
    "ekspozom": r"экспозом",
    "ekosistemnye-uslugi": r"экосистемн\w* услуг",
    "solastalgiya": r"соластальги",
    "one-health": r"one health|«едино\w* здоровь",
    "cirkadnye-ritmy": r"циркадн",
    "planetarnye-granicy": r"планетарн\w* границ",
    "mottainai": r"моттаинаи",
    "commons": r"commons|общее как институт|трагеди\w* общин",
    "place-based-education": r"place-based|педагогик\w* места",
    "skrytyy-uchebnyy-plan": r"скрыт\w* учебн\w* план",
    "slow-food": r"slow food",
    "regenerativnoe-selskoe-hozyaystvo": r"регенеративн",
    "ultraobrabotannye-produkty": r"ультраобработан",
    "flaygskam": r"флайгскам|flygskam",
    "biomimikriya": r"биомимикри",
    "voploschennaya-energiya": r"воплощённ\w* (?:энерги|углерод)",
    "topofiliya": r"топофили",
    "mikrobiom": r"микробиом",
    "dekarbonizaciya": r"декарбонизаци",
    "pfas": r"pfas|вечн\w* химикат",
    "konvivialnost": r"конвивиальн",
    "radikalnaya-monopoliya": r"радикальн\w* монопол",
    "sdvig-bazovoy-linii": r"сдвиг\w* базов\w* лини|shifting baseline",
}

SECTION_ORDER = ["Философия", "Психология", "Образование", "Сообщество", "Экономика",
                 "Технологии", "Архитектура", "Строительство", "Наука", "Здоровье",
                 "Питание", "Стиль жизни", "Путешествия", "Компост"]

STYLE = """<style>
.gl-graph{max-width:1100px;margin:0 auto 3rem;padding:0 4rem;}
.gl-graph-head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:1rem;margin-bottom:1rem;}
.gl-graph-head h2{font-family:'Cormorant Garamond',serif;font-size:1.9rem;font-weight:300;}
.gl-graph-head h2 em{font-style:italic;color:var(--moss);}
.gl-graph-head p{font-size:.82rem;color:var(--ink-light);max-width:460px;line-height:1.7;}
.gl-graph-scroll{overflow-x:auto;background:var(--warm);border:1px solid rgba(74,124,89,.15);}
.gl-graph svg{width:100%;height:auto;display:block;}
.gl-graph .e{stroke:var(--moss);fill:none;transition:opacity .2s,stroke-width .2s;}
.gl-graph .n{cursor:pointer;}
.gl-graph .n circle{fill:var(--paper);stroke:var(--moss);stroke-width:1.5;transition:fill .2s;}
.gl-graph .n text{font-family:'Jost',sans-serif;font-size:13px;fill:var(--ink);}
.gl-graph .n.lone circle{stroke:var(--sage);stroke-dasharray:2 2;}
.gl-graph .n.lone text{fill:var(--ink-light);}
.gl-graph svg.hl .e{opacity:.06;}
.gl-graph svg.hl .e.on{opacity:.9;stroke-width:2.2;}
.gl-graph svg.hl .n{opacity:.3;}
.gl-graph svg.hl .n.on{opacity:1;}
.gl-graph svg.hl .n.me circle{fill:var(--moss);}
.gl-graph .n:focus{outline:none;}
.gl-graph .n:focus circle{stroke-width:3;}
.term-rel{margin-top:1rem;padding-top:.9rem;border-top:1px solid rgba(74,124,89,.15);font-size:.8rem;line-height:1.7;color:var(--ink-light);}
.term-rel b{display:block;font-size:.6rem;letter-spacing:.16em;text-transform:uppercase;font-weight:400;color:var(--sage);margin:.3rem 0 .15rem;}
.term-rel a{color:var(--moss);text-decoration:none;border-bottom:1px dotted rgba(74,124,89,.5);}
.term-rel a:hover{border-bottom-style:solid;}
.term-card:target{outline:2px solid var(--moss);outline-offset:4px;}
@media(max-width:720px){.gl-graph{padding:0 1.5rem;}.gl-graph svg{width:760px;max-width:none;}}
</style>
"""

SCRIPT = """<script>
(function(){var g=document.getElementById('glGraph');if(!g)return;
function on(id){g.classList.add('hl');var nb=(g.getAttribute('data-nb-'+id)||'').split(' ');
g.querySelectorAll('.n').forEach(function(n){var k=n.getAttribute('data-id');n.classList.toggle('on',k===id||nb.indexOf(k)>=0);n.classList.toggle('me',k===id);});
g.querySelectorAll('.e').forEach(function(e){e.classList.toggle('on',e.getAttribute('data-a')===id||e.getAttribute('data-b')===id);});}
function off(){g.classList.remove('hl');}
g.querySelectorAll('.n').forEach(function(n){var id=n.getAttribute('data-id');
n.addEventListener('mouseenter',function(){on(id)});n.addEventListener('mouseleave',off);
n.addEventListener('focus',function(){on(id)});n.addEventListener('blur',off);
function go(){var c=document.getElementById(id);if(!c)return;document.querySelectorAll('.filter-btn[data-filter="all"],.filter-btn[data-filter="Все"]').forEach(function(b){b.click()});
c.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'center'});try{history.replaceState(null,'','#'+id)}catch(e){}}
n.addEventListener('click',go);n.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();go()}});});})();
</script>
"""


def text_of(f):
    s = open(f, encoding="utf-8").read()
    i, j = s.find("<main"), s.rfind("</main>")
    s = s[i:j] if i >= 0 else s
    s = re.sub(r"<!-- %s:(\w[\w-]*) -->.*?<!-- /%s:\1 -->" % (MARK, MARK), " ", s, flags=re.S)
    s = re.sub(r"<(style|script)[^>]*>.*?</\1>", " ", s, flags=re.S)
    s = re.split(r'<(?:section|div) class="(?:related|rel|sec-mat)[" ]', s)[0]
    return re.sub(r"<[^>]+>", " ", s).lower()


def title(f):
    t = META.get(f, {}).get("title", f)
    return re.sub(r" — Лаборатория №\d+$", "", t)


def main():
    g = open("glossary.html", encoding="utf-8").read()
    sec, name = {}, {}
    for tag, nm in re.findall(r'(<div class="term-card"[^>]*>)(?:<span[^>]*></span>)?\s*<div class="term-header">\s*'
                              r'<div class="term-name">([^<]+)</div>', g):
        cid = re.search(r'id="([^"]+)"', tag).group(1)
        sec[cid] = re.search(r'data-section="([^"]+)"', tag).group(1)
        name[cid] = nm
    missing = [s for s in sec if s not in FORMS]
    if missing:
        print("нет форм для:", ", ".join(missing))
    pats = {s: re.compile(r"(?<![а-яёa-z])(?:%s)" % FORMS[s]) for s in sec if s in FORMS}

    where = {s: [] for s in sec}
    for f in sorted(glob.glob("*.html")):
        if not f.startswith(CONTENT):
            continue
        t = text_of(f)
        for s, p in pats.items():
            c = len(p.findall(t))
            if c:
                where[s].append((c, f))
    for s in where:
        where[s].sort(key=lambda x: (-x[0], x[1]))
    pages = {s: set(f for _, f in where[s]) for s in where}

    edges = {}
    ids = list(sec)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            w = len(pages[a] & pages[b])
            if w:
                edges[(a, b)] = w
    near = {s: [] for s in sec}
    for (a, b), w in edges.items():
        near[a].append((w, b))
        near[b].append((w, a))
    for s in near:
        near[s].sort(key=lambda x: (-x[0], name[x[1]]))

    # схема: понятия по кругу, сгруппированные по разделам
    order = sorted(ids, key=lambda s: (SECTION_ORDER.index(sec[s]) if sec[s] in SECTION_ORDER else 99,
                                       name[s]))
    W, H, R = 1000, 900, 250
    cx, cy = W / 2, H / 2
    pos = {}
    for k, s in enumerate(order):
        a = -math.pi / 2 + 2 * math.pi * k / len(order)
        pos[s] = (cx + R * math.cos(a), cy + R * math.sin(a), a)
    maxw = max(edges.values()) if edges else 1
    svg = ['<svg id="glGraph" viewBox="0 0 %d %d" role="group" aria-label="Карта понятий: '
           'линии соединяют понятия, которые встречаются в одних и тех же материалах"' % (W, H)]
    for s in ids:
        svg.append(' data-nb-%s="%s"' % (s, " ".join(b for _, b in near[s])))
    svg.append(">\n")
    for (a, b), w in sorted(edges.items(), key=lambda x: x[1]):
        x1, y1, _ = pos[a]
        x2, y2, _ = pos[b]
        # дуга с изгибом к центру
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        qx, qy = cx + (mx - cx) * 0.35, cy + (my - cy) * 0.35
        svg.append('<path class="e" data-a="%s" data-b="%s" d="M%.1f %.1fQ%.1f %.1f %.1f %.1f" '
                   'stroke-width="%.2f" opacity="%.2f"/>\n'
                   % (a, b, x1, y1, qx, qy, x2, y2, 0.6 + 2.4 * w / maxw, 0.18 + 0.5 * w / maxw))
    for s in order:
        x, y, a = pos[s]
        r = 4 + min(9, 1.3 * len(pages[s]))
        deg = math.degrees(a)
        if math.cos(a) >= 0:
            tx, rot, anchor = x + r + 6, deg, "start"
        else:
            tx, rot, anchor = x - r - 6, deg + 180, "end"
        ty = y + 4
        lone = "" if near[s] else " lone"
        svg.append('<g class="n%s" data-id="%s" tabindex="0" role="link" aria-label="%s: материалов %d">'
                   '<circle cx="%.1f" cy="%.1f" r="%.1f"/><text x="%.1f" y="%.1f" text-anchor="%s" transform="rotate(%.1f %.1f %.1f)">%s</text></g>\n'
                   % (lone, s, escape(name[s]), len(pages[s]), x, y, r, tx, ty, anchor, rot, x, y,
                      escape(name[s].split(" / ")[0])))
    svg.append("</svg>")

    n_edges = len(edges)
    block = ('<!-- %s:glgraph -->\n<section class="gl-graph" aria-labelledby="glGraphH">\n'
             '  <div class="gl-graph-head"><h2 id="glGraphH">Карта <em>понятий</em></h2>'
             '<p>Линия соединяет понятия, которые встречаются в одних и тех же материалах сайта; '
             'чем толще линия, тем таких материалов больше. Наведите на понятие, чтобы увидеть соседей, '
             'нажмите — чтобы перейти к определению. На телефоне схему можно сдвигать в сторону. Связей: %d.</p></div>\n  <div class="gl-graph-scroll">%s</div>\n</section>\n%s'
             '<!-- /%s:glgraph -->\n' % (MARK, n_edges, "".join(svg), SCRIPT, MARK))

    g = re.sub(r"<!-- %s:glgraph -->.*?<!-- /%s:glgraph -->\n" % (MARK, MARK), "", g, flags=re.S)
    g = re.sub(r"<!-- %s:glstyle -->.*?<!-- /%s:glstyle -->\n" % (MARK, MARK), "", g, flags=re.S)
    g = re.sub(r"\s*<!-- %s:termrel -->.*?<!-- /%s:termrel -->" % (MARK, MARK), "", g, flags=re.S)
    g = g.replace("</head>", "<!-- %s:glstyle -->\n%s<!-- /%s:glstyle -->\n</head>" % (MARK, STYLE, MARK), 1)
    i = g.find('<div class="filters"')
    if i < 0:
        i = g.find('<div class="terms-grid"')
    g = g[:i] + block + g[i:]

    def rel(m):
        s = m.group(1)
        parts = []
        if any(not f.startswith("section-") for _, f in where[s]):
            parts.append("<b>Где на сайте</b>" + " · ".join(
                '<a href="%s">%s</a>' % (f, escape(title(f)))
                for _, f in [x for x in where[s] if not x[1].startswith("section-")][:MAX_WHERE]))
        if near[s]:
            parts.append("<b>Связано с</b>" + " · ".join(
                '<a href="#%s">%s</a>' % (b, escape(name[b])) for _, b in near[s][:MAX_NEAR]))
        if not parts:
            return m.group(0)
        return (m.group(0) + '\n      <!-- %s:termrel --><div class="term-rel">%s</div><!-- /%s:termrel -->'
                % (MARK, "".join(parts), MARK))

    g = re.sub(r'<div class="term-card"[^>]*?id="([^"]+)"[^>]*>(?:<span[^>]*></span>)?\s*<div class="term-header">.*?<div class="term-source">.*?</div>',
               rel, g, flags=re.S)
    open("glossary.html", "w", encoding="utf-8").write(g)
    used = sum(1 for s in sec if where[s])
    print("glossary.html: %d понятий, из них %d встречаются в материалах; связей %d"
          % (len(sec), used, n_edges))


if __name__ == "__main__":
    main()
