#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Раздел «Технологии» — главная страница раздела по направлениям.

    python3 build/make_tech_hub.py

Собирает section-technologies.html: под шапкой раздела — фильтр масштаба,
вводный блок «Как думать о технологиях», семь направлений и практический
блок «Технологии дома». У каждого материала и у каждой темы «скоро» —
метки масштаба: дом · город · страна · планета. Фильтр работает в
assets/global.js; без JavaScript видно всё.

Чтобы добавить материал, допишите его файл в список нужного направления
(DIRS ниже) с метками масштаба; название, описание и рубрика берутся из
build/pages.json. Тему из «скоро», по которой вышел материал, удалите.

Блок помечен ECO:MANAGED:techhub, повторный запуск его заменяет. Общий
список «Читать по теме» на этой странице не нужен: make_section_lists.py
его здесь не ставит.
"""
import json
import os
import re
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

import sys
sys.path.insert(0, os.path.join(ROOT, "build"))
from make_section_lists import section_of, kind_of  # noqa: E402

PAGE = "section-technologies.html"
MARK = "ECO:MANAGED"
META = json.load(open("build/pages.json", encoding="utf-8"))

SCALES = [("home", "Дом"), ("city", "Город"), ("country", "Страна"), ("planet", "Планета")]
SC = dict(SCALES)

# Направление: id, номер, ярлык, заголовок (HTML), вводный абзац,
# материалы [(файл, "метки")], темы «скоро» [(название, пояснение, "метки")],
# дополнительный HTML после карточек.
DIRS = [
    dict(id="lens", num="00", tag="Как думать о технологиях",
         h2="Как думать<br><em>о технологиях</em>",
         lead="Прежде чем спрашивать, «зелёная» ли технология, стоит спросить другое: "
              "в каком масштабе она работает, что с ней происходит за весь срок жизни "
              "и не съест ли выигрыш рост потребления. Здесь — история, философия "
              "и инструменты оценки, которые пригодятся в любом направлении ниже.",
         items=[("essay-tech-history.html", "planet"),
                ("essay-rebound.html", "home planet"),
                ("essay-eco-technologies.html", "city country"),
                ("essay-biomimicry.html", "home city"),
                ("lab-benyus-engineer.html", "country"),
                ("lab-illich-benyus.html", "city"),
                ("lab-heidegger-builder.html", "city"),
                ("term-conviviality.html", "home city"),
                ("essay-low-tech.html", "home city"),
                ("essay-life-cycle.html", "home country")],
         soon=[],
         extra="paradox"),
    dict(id="energy", num="01", tag="Энергия",
         h2="Энергия: от источника<br><em>до розетки</em>",
         lead="Откуда берутся электричество и тепло, сколько углерода стоит киловатт-час "
              "и что можно сделать дома, а что решается только на уровне энергосистемы.",
         items=[("essay-clean-electricity.html", "country"),
                ("essay-renewable-energy.html", "home"),
                ("essay-rooftop-solar.html", "home"),
                ("essay-agrivoltaics.html", "country planet"),
                ("essay-biogas.html", "home country"),
                ("essay-hot-water.html", "home"),
                ("essay-heat-pumps.html", "home city"),
                ("essay-energy-storage.html", "home city country"),
                ("essay-second-life.html", "country planet"),
                ("essay-hydrogen.html", "country planet"),
                ("essay-geothermal.html", "home country"),
                ("essay-offshore-wind.html", "country planet"),
                ("essay-onshore-wind.html", "city country"),
                ("essay-grids.html", "city country"),
                ("essay-nuclear-today.html", "country"),
                ("revision-nuclear.html", "country planet"),
                ("map-energy.html", "country planet")],
         soon=[]),
    dict(id="materials", num="02", tag="Материалы и вещи",
         h2="Материалы, промышленность<br><em>и вещи</em>",
         lead="Из чего сделан мир вокруг: металлы для «чистого» перехода, промышленные "
              "выбросы, строительные отходы, ремонт вместо замены — и биографии вещей "
              "от шахты до полки.",
         items=[("essay-cement-steel.html", "country planet"),
                ("essay-critical-minerals.html", "planet"),
                ("place-kola.html", "country"),
                ("essay-right-to-repair.html", "home country"),
                ("essay-repair-cafe.html", "home city"),
                ("essay-fast-fashion.html", "home planet"),
                ("thing-battery.html", "home planet"),
                ("lab-jacket-biography.html", "home planet"),
                ("essay-construction-waste.html", "city"),
                ("essay-reclaimed.html", "home"),
                ("essay-recycling.html", "home city"),
                ("essay-incineration.html", "city country"),
                ("essay-landfills.html", "city planet"),
                ("essay-reuse.html", "home city"),
                ("essay-kids-things.html", "home city"),
                ("essay-plastics.html", "home planet"),
                ("essay-bioplastics.html", "home city"),
                ("essay-sand.html", "city planet"),
                ("essay-aluminium.html", "home planet"),
                ("essay-copper.html", "country planet"),
                ("essay-circular-economy.html", "city country"),
                ("number-embodied.html", "home")],
         soon=[]),
    dict(id="water", num="03", tag="Вода",
         h2="Вода: от дома<br><em>до города</em>",
         lead="Вода — замкнутый цикл, который мы разорвали трубами и асфальтом. Как "
              "собирать дождь, тратить меньше и строить города, которые впитывают "
              "воду, а не сбрасывают её.",
         items=[("essay-rainwater.html", "home"),
                ("essay-water-saving.html", "home"),
                ("essay-water-wise-garden.html", "home"),
                ("essay-sponge-city.html", "city"),
                ("essay-wastewater.html", "home city"),
                ("essay-pharma-water.html", "home planet"),
                ("essay-desalination.html", "city country"),
                ("essay-groundwater.html", "country planet"),
                ("essay-bottled-water.html", "home city"),
                ("essay-water-filters.html", "home"),
                ("essay-dry-toilets.html", "home city"),
                ("essay-dams-rivers.html", "country"),
                ("essay-virtual-water.html", "planet")],
         soon=[]),
    dict(id="food", num="04", tag="Еда и земля",
         h2="Еда<br><em>и земля</em>",
         lead="Сельское хозяйство — крупнейший пользователь земли и пресной воды на "
              "планете. От пермакультурного участка и живой почвы до вопроса, может "
              "ли органическое земледелие накормить мир.",
         items=[("essay-permaculture.html", "home city"),
                ("essay-hydroponics.html", "city country"),
                ("essay-fertilizers.html", "home planet"),
                ("essay-aquaculture.html", "country planet"),
                ("essay-fishing.html", "home planet"),
                ("essay-precision-farming.html", "country"),
                ("essay-alt-protein.html", "home planet"),
                ("essay-pets.html", "home city"),
                ("essay-gene-editing.html", "planet"),
                ("essay-regenerative-farming.html", "country planet"),
                ("essay-living-soil.html", "home planet"),
                ("essay-food-waste.html", "home planet"),
                ("essay-pollinators.html", "home planet"),
                ("essay-urban-gardens.html", "home city"),
                ("essay-green-burial.html", "home city"),
                ("essay-coffee-cocoa.html", "home planet"),
                ("essay-dacha-compost.html", "home"),
                ("thing-tomato.html", "country"),
                ("revision-organic.html", "planet"),
                ("number-third.html", "planet")],
         soon=[]),
    dict(id="transport", num="05", tag="Транспорт и город",
         h2="Транспорт<br><em>и город</em>",
         lead="Как мы перемещаемся и чем дышим: самолёты, город коротких расстояний, "
              "воздух улиц.",
         items=[("essay-ev-or-bus.html", "home city"),
                ("essay-rail-freight.html", "city country"),
                ("essay-cycling.html", "city"),
                ("essay-light-pollution.html", "city"),
                ("essay-noise.html", "home city"),
                ("essay-tyres.html", "home city"),
                ("essay-night-trains.html", "country planet"),
                ("essay-sport.html", "city planet"),
                ("essay-road-salt.html", "home city"),
                ("essay-e-scooters.html", "home city"),
                ("essay-aviation-fuel.html", "country planet"),
                ("essay-shipping.html", "planet"),
                ("essay-electric-boats.html", "city country"),
                ("essay-flight-carbon.html", "planet"),
                ("lab-15min-city.html", "city"),
                ("essay-clean-air.html", "city")],
         soon=[]),
    dict(id="digital", num="06", tag="Цифровые технологии и ИИ",
         h2="Цифровые технологии<br><em>и ИИ</em>",
         lead="У цифрового мира есть вес: серверы, вода для охлаждения, редкие металлы. "
              "И есть влияние на то, как мы думаем, учимся и договариваемся.",
         items=[("essay-ai-datacenters.html", "country planet"),
                ("essay-ai-climate.html", "planet"),
                ("essay-satellites.html", "country planet"),
                ("essay-space-debris.html", "planet"),
                ("essay-digital-twins.html", "city"),
                ("essay-e-waste.html", "home planet"),
                ("essay-digital-sobriety.html", "home"),
                ("essay-remote-work.html", "home city"),
                ("thing-server.html", "country planet"),
                ("essay-knowledge-web.html", "planet"),
                ("lab-bateson-gpt.html", "home"),
                ("lab-illich-social.html", "city"),
                ("essay-network-states.html", "country")],
         soon=[]),
    dict(id="climate", num="07", tag="Климатические технологии",
         h2="Климатические технологии:<br><em>углерод и адаптация</em>",
         lead="Как забрать углерод из атмосферы — и как жить в климате, который уже "
              "изменился.",
         items=[("essay-carbon-capture.html", "country planet"),
                ("essay-wildfires.html", "country planet"),
                ("essay-permafrost.html", "country planet"),
                ("essay-artificial-snow.html", "country planet"),
                ("essay-peatlands.html", "country planet"),
                ("essay-reforestation.html", "country planet"),
                ("essay-geoengineering.html", "planet"),
                ("essay-city-heat.html", "city"),
                ("essay-trees-carbon.html", "planet"),
                ("essay-carbon-offsets.html", "country planet"),
                ("essay-carbon-markets.html", "country"),
                ("essay-heat-health.html", "home city"),
                ("essay-refrigerants.html", "home planet")],
         soon=[]),
    dict(id="home", num="08", tag="Технологии дома",
         h2="Технологии<br><em>дома</em>",
         lead="Практический блок: цикл «Дом по климату» — проектирование под климат, "
              "пассивное отопление и охлаждение, выбор материалов. Подробнее о стенах, "
              "материалах и типах домов — в разделах "
              "<a href=\"section-architecture.html\">«Архитектура»</a> и "
              "<a href=\"section-construction.html\">«Строительство»</a>.",
         items=[("essay-design-climate.html", "home"),
                ("essay-passive-design.html", "home"),
                ("essay-passive-heating.html", "home"),
                ("essay-passive-cooling.html", "home"),
                ("essay-smart-home.html", "home"),
                ("essay-induction.html", "home"),
                ("essay-laundry.html", "home"),
                ("essay-new-year.html", "home city"),
                ("essay-windows.html", "home"),
                ("essay-energy-labels.html", "home"),
                ("essay-green-roofs.html", "home city"),
                ("essay-building-technologies.html", "home")],
         soon=[]),
]

PARADOX = """
  <div class="th-paradox dark-block">
    <div class="th-paradox-label">Парадокс Джевонса · эффект отскока</div>
    <h3>Эффективность потребляет больше</h3>
    <p>В 1865 году экономист Уильям Джевонс заметил: когда паровые машины стали тратить меньше угля, общее потребление угля выросло. Более эффективная технология удешевляет каждую единицу блага — и люди потребляют больше. Этот эффект преследует зелёные технологии до сих пор: экономичный автомобиль подталкивает ездить больше, энергоэффективные дома строят просторнее. Подробно — в эссе <a href="essay-rebound.html" style="color:var(--cream);">«Эффект отскока»</a>.</p>
  </div>"""

STYLE = """<!-- %s:techstyle -->
<style>
.th-filter{position:sticky;top:63px;z-index:30;display:flex;flex-wrap:wrap;align-items:center;gap:.5rem;
  padding:.9rem 4rem;background:var(--paper);border-bottom:1px solid rgba(74,124,89,.15);}
.no-js .th-filter{display:none;}
.th-filter-l{font-size:.66rem;letter-spacing:.18em;text-transform:uppercase;color:var(--sage-text,#586a54);margin-right:.4rem;}
.th-fb{font:inherit;font-size:.78rem;letter-spacing:.04em;color:var(--ink-light);background:transparent;
  border:1px solid rgba(74,124,89,.3);border-radius:2rem;padding:.35rem .95rem;cursor:pointer;transition:background .2s,color .2s;}
.th-fb:hover{border-color:var(--moss);}
.th-fb[aria-pressed="true"]{background:var(--moss);border-color:var(--moss);color:#fff;}
.th-fb .th-n{opacity:.7;margin-left:.3rem;font-size:.72rem;}
.th-filter-note{flex-basis:100%%;font-size:.78rem;color:var(--ink-light);margin-top:.2rem;}
.th-filter-note:empty{display:none;}
.th-intro{padding:4.5rem 4rem 1rem;max-width:880px;}
.th-intro p{font-size:1rem;line-height:1.85;color:var(--ink-light);margin-bottom:1rem;}
.th-scale-legend{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:rgba(74,124,89,.15);
  border:1px solid rgba(74,124,89,.15);margin:2rem 0 0;}
.th-scale-legend div{background:var(--paper);padding:1rem 1.1rem;font-size:.8rem;line-height:1.55;color:var(--ink-light);}
.th-scale-legend b{display:block;font-weight:500;color:var(--ink);margin-bottom:.25rem;font-size:.85rem;}
.th-dir{padding:4.5rem 4rem;border-bottom:1px solid rgba(74,124,89,.1);scroll-margin-top:130px;}
.th-dir:nth-of-type(even){background:var(--cream);}
.th-head{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.15fr);gap:3rem;align-items:end;margin-bottom:2.2rem;}
.th-head h2{margin-bottom:0;}
.th-lead{font-size:.95rem;line-height:1.85;color:var(--ink-light);}
.th-lead a{color:var(--moss);}
.th-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:1px;
  background:rgba(74,124,89,.15);border:1px solid rgba(74,124,89,.15);}
.th-card{background:var(--paper);padding:1.3rem 1.4rem 1.2rem;text-decoration:none;color:inherit;
  display:flex;flex-direction:column;transition:background .2s;}
a.th-card:hover{background:var(--warm);}
.th-kind{font-size:.62rem;letter-spacing:.16em;text-transform:uppercase;color:var(--clay-text,#855c36);margin-bottom:.55rem;}
.th-from{letter-spacing:.06em;text-transform:none;color:var(--sage-text,#586a54);}
.th-name{font-family:'Cormorant Garamond',serif;font-size:1.2rem;line-height:1.28;color:var(--ink);margin-bottom:.45rem;}
.th-desc{font-size:.8rem;line-height:1.62;color:var(--ink-light);margin-bottom:.8rem;}
.th-sc{margin-top:auto;display:flex;flex-wrap:wrap;gap:.3rem;}
.th-sc span{font-size:.64rem;letter-spacing:.08em;text-transform:uppercase;color:var(--moss);
  border:1px solid rgba(74,124,89,.28);border-radius:1rem;padding:.12rem .55rem;}
.th-soon{background:transparent;border:1px dashed rgba(74,124,89,.35);margin:-1px;}
.th-dir:nth-of-type(even) .th-soon{background:var(--cream);}
.th-dir:nth-of-type(odd) .th-soon{background:var(--paper);}
.th-soon .th-kind{color:var(--sage-text,#586a54);}
.th-soon .th-name{color:var(--ink-light);font-style:italic;}
.th-empty{font-size:.85rem;color:var(--ink-light);padding:1.2rem 0 0;}
.th-card.th-off{display:none;}
.th-paradox{background:var(--ink);padding:2.6rem 3rem;margin-top:2.5rem;}
.th-paradox-label{font-size:.65rem;letter-spacing:.2em;text-transform:uppercase;color:var(--sage);margin-bottom:1rem;}
.th-paradox h3{font-family:'Cormorant Garamond',serif;font-size:1.5rem;font-weight:300;color:var(--cream);margin-bottom:.9rem;}
.th-paradox p{font-size:.88rem;line-height:1.8;color:rgba(211,230,208,.75);max-width:820px;}
@media(max-width:900px){.th-head{grid-template-columns:1fr;gap:1rem;}.th-scale-legend{grid-template-columns:1fr 1fr;}}
@media(max-width:720px){.th-filter{padding:.7rem 1.5rem;gap:.4rem;}.th-intro{padding:3rem 1.5rem .5rem;}
  .th-dir{padding:3rem 1.5rem;}.th-paradox{padding:1.8rem 1.5rem;}
  .th-fb{padding:.3rem .75rem;font-size:.74rem;}}
</style>
<!-- /%s:techstyle -->
""" % (MARK, MARK)


def chips(sc):
    return "".join("<span>%s</span>" % SC[s] for s in sc.split())


def card(f, sc):
    m = META.get(f)
    if not m or not os.path.exists(f):
        print("  нет страницы, пропущено:", f)
        return "", set()
    d = m.get("description", "")
    if len(d) > 125:
        d = d[:122].rsplit(" ", 1)[0] + "…"
    sec = section_of(f)
    frm = ""
    if sec and sec != "Технологии":
        frm = ' <span class="th-from">· раздел «%s»</span>' % sec
    title = re.sub(r"\s+—\s+Лаборатория №\d+$", "", m.get("title", f))
    return ('    <a class="th-card" href="%s" data-scale="%s">\n'
            '      <div class="th-kind">%s%s</div>\n'
            '      <div class="th-name">%s</div>\n'
            '      <div class="th-desc">%s</div>\n'
            '      <div class="th-sc">%s</div>\n    </a>\n'
            % (f, sc, kind_of(f), frm, escape(title, False), escape(d, False), chips(sc))), set(sc.split())


def soon_card(t, d, sc):
    return ('    <div class="th-card th-soon" data-scale="%s">\n'
            '      <div class="th-kind">Скоро</div>\n'
            '      <div class="th-name">%s</div>\n'
            '      <div class="th-desc">%s</div>\n'
            '      <div class="th-sc">%s</div>\n    </div>\n'
            % (sc, escape(t, False), escape(d, False), chips(sc)))


def build():
    counts = {k: 0 for k, _ in SCALES}
    total = 0
    sections = ""
    for d in DIRS:
        cards = ""
        for f, sc in d["items"]:
            c, tags = card(f, sc)
            if c:
                cards += c
                total += 1
                for t in tags:
                    counts[t] += 1
        for t, desc, sc in d["soon"]:
            cards += soon_card(t, desc, sc)
        extra = PARADOX if d.get("extra") == "paradox" else ""
        sections += ('<section class="th-dir" id="%s">\n'
                     '  <div class="section-label"><span class="section-label-num">%s</span>'
                     '<span class="section-label-line"></span>'
                     '<span class="section-label-tag">%s</span></div>\n'
                     '  <div class="th-head">\n    <h2>%s</h2>\n    <p class="th-lead">%s</p>\n  </div>\n'
                     '  <div class="th-grid">\n%s  </div>\n'
                     '  <p class="th-empty" hidden>В этом направлении пока нет материалов такого масштаба.</p>%s\n'
                     '</section>\n\n' % (d["id"], d["num"], d["tag"], d["h2"], d["lead"], cards, extra))

    toc = "".join('  <a href="#%s">%s</a>\n' % (d["id"], d["tag"] if d["id"] != "lens" else "Как думать")
                  for d in DIRS)
    btns = '  <button type="button" class="th-fb" data-scale="all" aria-pressed="true">Все<span class="th-n">%d</span></button>\n' % total
    btns += "".join('  <button type="button" class="th-fb" data-scale="%s" aria-pressed="false">%s<span class="th-n">%d</span></button>\n'
                    % (k, v, counts[k]) for k, v in SCALES)

    block = ('<!-- %s:techhub -->\n'
             '<div class="toc-bar">\n%s</div>\n\n'
             '<div class="th-filter" role="group" aria-label="Фильтр по масштабу">\n'
             '  <span class="th-filter-l">Масштаб</span>\n%s'
             '  <p class="th-filter-note" aria-live="polite"></p>\n</div>\n\n'
             '<section class="th-intro">\n'
             '  <p>Технологии — это не только гаджеты и солнечные панели. Это всё, чем общество '
             'добывает энергию, превращает сырьё в вещи, получает воду и еду, перемещается и '
             'обменивается знанием. Раздел устроен по этим системам: семь направлений, перед '
             'ними — как вообще оценивать технологию, после — практический блок про дом.</p>\n'
             '  <p>У каждого материала есть метка масштаба: одна и та же технология выглядит '
             'по-разному на крыше дома и в энергосистеме страны. Пунктиром отмечены темы, '
             'которые готовятся.</p>\n'
             '  <div class="th-scale-legend">\n'
             '    <div><b>Дом</b>Квартира, дом, участок: что можно сделать своими руками.</div>\n'
             '    <div><b>Город</b>Улицы, кварталы, общины, муниципальные системы.</div>\n'
             '    <div><b>Страна</b>Энергосистема, промышленность, законы и рынки.</div>\n'
             '    <div><b>Планета</b>Глобальные цепочки, климат и ресурсы Земли.</div>\n'
             '  </div>\n</section>\n\n'
             '%s<!-- /%s:techhub -->\n' % (MARK, toc, btns, sections, MARK))

    s = open(PAGE, encoding="utf-8").read()
    if "<!-- %s:techhub -->" % MARK in s:
        s = re.sub(r"<!-- %s:techhub -->.*?<!-- /%s:techhub -->\n" % (MARK, MARK), lambda m: block, s, flags=re.S)
    else:
        i = s.index("<!-- TOC -->")
        j = s.index("</main>")
        s = s[:i] + block + s[j:]
    s = re.sub(r"<!-- %s:techstyle -->.*?<!-- /%s:techstyle -->\n" % (MARK, MARK), "", s, flags=re.S)
    s = s.replace("</head>", STYLE + "</head>", 1)
    open(PAGE, "w", encoding="utf-8").write(s)
    print("  %s: %d материалов, по масштабу %s" % (PAGE, total,
          ", ".join("%s %d" % (v, counts[k]) for k, v in SCALES)))


if __name__ == "__main__":
    build()
