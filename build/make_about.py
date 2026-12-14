#!/usr/bin/env python3
"""Пересобирает блок «Карта ресурса» на странице about.html.

Цифры (сколько эссе, лабораторий, терминов глоссария, имён в указателе,
циклов статей) берутся из build/pages.json, build/sections.json,
glossary.html и thinkers.html, поэтому их не нужно обновлять руками.
Всё, что скрипт пишет, лежит между <!-- ECO:MANAGED:aboutmap --> и
<!-- /ECO:MANAGED:aboutmap -->. Скрипт идемпотентен.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

PAGES = json.load(open("build/pages.json", encoding="utf-8"))
SERIES = json.load(open("build/sections.json", encoding="utf-8")).get("series", {})

# Подразделы: живут внутри основных разделов, отдельной строкой в меню не выводятся.
SUBSECTIONS = {"section-compost.html", "section-construction.html",
               "section-humanities.html", "section-natural-sciences.html",
               "section-psychology-schools.html", "section-ecopsychology.html"}
# Большие обзоры с навигационной картой в начале статьи.
OVERVIEWS = ["essay-psychology-basics.html", "essay-psychology-history.html",
             "essay-sociology-basics.html", "essay-knowledge-web.html",
             "essay-standard-cosmology.html", "essay-ten-discoveries.html"]

# Короткое описание цикла для карты; ключ — id цикла из build/sections.json.
SERIES_ABOUT = {
    "home-climate": "Как спроектировать и обустроить дом под свой климат: от ориентации "
                    "и пассивного отопления до воды, энергии и строительного мусора.",
}

MONTHS = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля",
          "августа", "сентября", "октября", "ноября", "декабря"]


def plural(n, one, few, many):
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many


def live(fn):
    return os.path.exists(fn) and not PAGES[fn].get("noindex")


def count(prefix, kind="article"):
    return sum(1 for fn, m in PAGES.items()
               if fn.startswith(prefix) and m.get("kind") == kind and live(fn))


def count_in(fn, pattern):
    try:
        return len(re.findall(pattern, open(fn, encoding="utf-8").read()))
    except OSError:
        return 0


def human_date(iso):
    y, m, d = (int(x) for x in iso[:10].split("-"))
    return "%d %s %d" % (d, MONTHS[m - 1], y)


def cell(href, label, name, desc, extra=""):
    return ('    <a href="%s" class="map-cell%s">\n'
            '      <div class="map-cell-label">%s</div>\n'
            '      <div class="map-cell-name">%s</div>\n'
            '      <div class="map-cell-desc">%s</div>\n'
            '    </a>\n' % (href, extra, label, name, desc))


def build_block():
    sections = [fn for fn, m in PAGES.items() if m.get("kind") == "section" and live(fn)]
    sub = len([fn for fn in sections if fn in SUBSECTIONS])
    main_n = len(sections) - sub
    essays = count("essay-")
    labs = count("lab-")
    rubric_n = sum(count(p) for p in ("number-", "place-", "thing-", "term-"))
    revisions = count("revision-")
    overviews = [fn for fn in OVERVIEWS if fn in PAGES and live(fn)]
    maps = sorted((fn for fn in PAGES if fn.startswith("map-") and live(fn)),
                  key=lambda fn: fn != "map-philosophy.html")
    terms = count_in("glossary.html", r'class="term-card"')
    names = count_in("thinkers.html", r'class="pl-item"')
    trails = count_in("paths.html", r'<h2>')

    series_cells = ""
    for key, s in SERIES.items():
        items = [fn for fn in s.get("items", []) if fn in PAGES and live(fn)]
        if not items:
            continue
        series_cells += cell(
            items[0], "Цикл", "«%s» <em>(%d)</em>" % (s["title"], len(items)),
            SERIES_ABOUT.get(key, "Статьи, которые читаются по порядку.")
            + " У каждой статьи цикла внизу — оглавление и переход «предыдущая / следующая».")

    # При одинаковой дате свежее то, что позже добавлено в pages.json.
    dated = sorted((m.get("date", ""), i, fn) for i, (fn, m) in enumerate(PAGES.items())
                   if m.get("kind") == "article" and m.get("date") and live(fn))
    last_date, _, last_fn = dated[-1]
    last_title = PAGES[last_fn]["title"]

    cells = [
        cell("index.html#sections", "Основа",
             "Разделы <em>(%d + %d)</em>" % (main_n, sub),
             "%d %s жизни — от философии до путешествий — и %d %s внутри них: "
             "компост, строительство, гуманитарные и естественные науки, направления психологии "
             "и экопсихология. "
             "На странице раздела — темы, практики, честный взгляд и список материалов."
             % (main_n, plural(main_n, "сфера", "сферы", "сфер"),
                sub, plural(sub, "подраздел", "подраздела", "подразделов"))),
        cell("contents.html", "Тексты", "Эссе <em>(%d)</em>" % essays,
             "Длинные тексты на 10–40 минут чтения: исследовательские эссе, разборы, "
             "практические руководства. Если раздел — карта местности, "
             "то эссе — экспедиция в конкретное место."),
        cell(overviews[0] if overviews else "contents.html", "Тексты",
             "Большие обзоры <em>(%d)</em>" % len(overviews),
             "Путеводители по целой дисциплине — психологии, социологии, истории знания, "
             "космологии и астрономии. "
             "В начале каждого — кликабельная карта, по которой можно прыгать к нужной главе "
             "и возвращаться обратно."),
    ]
    cells.append(series_cells)
    cells += [
        cell("lab-heidegger-plastic.html", "Метод", "Лаборатории <em>(%d)</em>" % labs,
             "Один философский или научный инструмент против одной реальной проблемы. "
             "Стиль научной заметки: реагенты, наблюдение, гипотеза, результат."),
        cell("contents.html", "Рубрики", "Число, место, вещь, понятие <em>(%d)</em>" % rubric_n,
             "Короткие форматы с одним фокусом: одно число и его происхождение, одно место "
             "во времени, биография одной вещи, одно понятие, которое стоит знать."),
        cell("revisions.html", "Проверка",
             "Что не подтвердилось <em>(%d)</em>" % revisions,
             "Разборы прогнозов и убеждений — в том числе популярных в эко-движении, — "
             "которые не выдержали встречи с данными."),
        cell("glossary.html", "Язык", "Глоссарий <em>(%d)</em>" % terms,
             "%d %s с источниками и авторами — от алетейи до экспозома. "
             "В текстах термины подсвечиваются ссылками на глоссарий автоматически."
             % (terms, plural(terms, "термин", "термина", "терминов"))),
        cell("thinkers.html", "Язык", "Указатель имён <em>(%d)</em>" % names,
             "Мыслители, на которых сайт опирается и с которыми спорит, — "
             "и все тексты, где они появляются."),
        cell(maps[0] if maps else "contents.html", "Навигация", "Карты споров <em>(%d)</em>" % len(maps),
             "Интерактивные карты мыслителей: главные тезисы и дуги согласия и спора — "
             "история философии, экологическая мысль, социология и психология, споры об экономическом росте и об энергии."),
        cell("paths.html", "Навигация", "Тропы чтения <em>(%d)</em>" % trails,
             "Кураторские маршруты через разные разделы: с чего начать, как считать, "
             "где мы ошибались, если вы не согласны."),
        cell("map.html", "Навигация", "Карта, дерево, <em>поиск</em>",
             "Карта связей показывает отношения между разделами, дерево материалов — "
             "состав сайта, поиск находит текст по слову или имени."),
        cell(last_fn, "Свежее", "Обновлено <em>%s</em>" % human_date(last_date),
             "Последний материал — «%s». Все новые тексты появляются на главной "
             "в блоке «Свежее» и в RSS-ленте." % last_title,
             ' map-cell-new'),
    ]
    return ('<!-- ECO:MANAGED:aboutmap -->\n  <div class="map-grid">\n%s  </div>\n'
            '  <p class="map-note">Цифры на этой странице пересчитываются автоматически '
            'при каждой сборке сайта.</p>\n<!-- /ECO:MANAGED:aboutmap -->'
            % "".join(cells))


def main():
    fn = "about.html"
    html = open(fn, encoding="utf-8").read()
    pat = re.compile(r"<!-- ECO:MANAGED:aboutmap -->.*?<!-- /ECO:MANAGED:aboutmap -->", re.S)
    if not pat.search(html):
        print("about.html: нет блока ECO:MANAGED:aboutmap — пропускаю")
        return
    new = pat.sub(lambda _: build_block(), html, count=1)
    if new != html:
        open(fn, "w", encoding="utf-8").write(new)
        print("about.html: карта ресурса обновлена")
    else:
        print("about.html: без изменений")


if __name__ == "__main__":
    main()
