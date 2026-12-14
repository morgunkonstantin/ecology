#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ЭкоСознание — связи между картами споров и материалами сайта.

1. В каждой карте (map-*.html) у мыслителя появляется список «Читать на сайте»:
   материалы, где его фамилия упоминается не меньше MIN_MAP раз.
   Данные кладутся блоком ECO:MANAGED:mapread (window.ARGMAP_READ) перед
   данными карты; показывает их assets/argmap.js.
2. В конце материала, где мыслитель упоминается не меньше MIN_PAGE раз,
   появляется строка «На картах споров» со ссылками на его карточку (#p-id).
   Блок ECO:MANAGED:mapref ставится перед </main>.

Имена ищутся по основе фамилии с падежными окончаниями (END).
Для фамилий, которые легко спутать, основа задана вручную в KEYS.

Запуск из корня сайта:   python3 build/make_maplinks.py
"""

import glob
import json
import os
import re
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
META = json.load(open("build/pages.json", encoding="utf-8"))
MARK = "ECO:MANAGED"
MIN_MAP, MIN_PAGE, MAX_MAP, MAX_PAGE = 2, 3, 5, 6
END = r"(?:а|я|у|ю|ом|ем|ём|е|ы|и|ой|ей|ым|им|ов|ев)?"
MAPS = {"map-philosophy.html": "Карта философских споров",
        "map-ecology.html": "Карта экологической мысли",
        "map-social.html": "Карта социологии и психологии",
        "map-growth.html": "Карта спора о росте",
        "map-energy.html": "Карта спора об энергии"}
CONTENT = ("essay-", "lab-", "term-", "thing-", "place-", "number-", "revision-")

# Ручные шаблоны: составные имена и фамилии, которые легко спутать.
KEYS = {
    "Колин Кэмпбелл": r"Колин[а-яё]{0,3} Кэмпбелл[а-яё]{0,3}",
    "Будда Шакьямуни": r"Будд[а-яё]{0,3}", "Авиценна (Ибн Сина)": r"Авиценн[а-яё]{0,3}|Ибн Син[а-яё]{0,2}",
    "Аверроэс (Ибн Рушд)": r"Аверроэс[а-яё]{0,3}|Ибн Рушд[а-яё]{0,3}",
    "Зенон Элейский": r"Зенон[а-яё]{0,3} Элейск[а-яё]{0,3}", "Зенон Китийский": r"Зенон[а-яё]{0,3} Китийск[а-яё]{0,3}",
    "Франциск Ассизский": r"Франциск[а-яё]{0,3}", "Ансельм Кентерберийский": r"Ансельм[а-яё]{0,3}",
    "Фома Аквинский": r"Аквинск[а-яё]{0,3}|Фом[а-яё]{0,2} Аквинск", "Уильям Оккам": r"Оккам[а-яё]{0,3}",
    "Диоген Синопский": r"Диоген[а-яё]{0,3}", "Махатма Ганди": r"Ганди", "Нисида Китаро": r"Нисид[а-яё]{0,2}",
    "Хань Фэй": r"Хань Фэ[йя]", "Чжу Си": r"Чжу Си", "Ван Янмин": r"Ван Янмин[а-яё]{0,3}",
    "Дай Чжэнь": r"Дай Чжэн[ья]", "Симона де Бовуар": r"Бовуар", "Карл Густав Юнг": r"Юнг[а-яё]{0,2}",
    "Линн Уайт-младший": r"Уайт[а-яё]{0,2}", "Г. В. Ф. Гегель": r"Гегел[а-яё]{0,3}",
    "Ульрих Бек": r"Ульрих[а-яё]{0,2} Бек[а-яё]{0,2}", "Аарон Бек": r"Аарон[а-яё]{0,2} Бек[а-яё]{0,2}",
    "Уильям Джеймс": r"Уильям[а-яё]{0,2} Джеймс[а-яё]{0,2}", "Адам Смит": r"Адам[а-яё]{0,2} Смит[а-яё]{0,2}",
    "Томас Кун": r"Кун(?:а|у|ом|е)?", "Джордж Герберт Мид": r"Мид(?:а|у|ом|е)?",
    "Робин Уолл Киммерер": r"Киммерер", "Джордж Перкинс Марш": r"Марш(?:а|у|ем|е)?",
    "Александр фон Гумбольдт": r"Гумбольдт[а-яё]{0,2}", "Эрнст Фридрих Шумахер": r"Шумахер[а-яё]{0,2}",
    "Чарлз Райт Миллс": r"Миллс[а-яё]{0,2}", "Беррес Фредерик Скиннер": r"Скиннер[а-яё]{0,2}",
    "Николас Джорджеску-Реген": r"Джорджеску-Реген[а-яё]{0,2}", "Джон Стюарт Милль": r"Милл[ья][а-яё]{0,2}",
    "Готфрид Лейбниц": r"Лейбниц[а-яё]{0,2}", "Иван Павлов": r"Павлов(?:а|у|ым|е)?",
    "Эрик Эриксон": r"Эриксон[а-яё]{0,2}", "Джон Уотсон": r"Уотсон[а-яё]{0,2}",
    "Джордж Беркли": r"Джордж[а-яё]{0,2} Беркли|епископ[а-яё]{0,2} Беркли",  # не университет
}


def pattern(name):
    if name in KEYS:
        core = KEYS[name]
    elif "-цзы" in name:
        core = re.escape(name)
    else:
        last = name.split()[-1]
        stem = last[:-1] if len(last) > 4 and last[-1] in "аяйь" else last
        core = re.escape(stem) + END
    return re.compile(r"(?<![А-Яа-яЁё-])(?:%s)(?![а-яё])" % core)


def body_text(s):
    i, j = s.find("<main"), s.rfind("</main>")
    s = s[i:j]
    s = re.sub(r"<!-- %s:(\w[\w-]*) -->.*?<!-- /%s:\1 -->" % (MARK, MARK), " ", s, flags=re.S)
    s = re.sub(r"<(style|script)[^>]*>.*?</\1>", " ", s, flags=re.S)
    # «Читать дальше» и списки материалов не считаем
    s = re.split(r'<(?:section|div) class="(?:related|rel|sec-mat)[" ]', s)[0]
    return re.sub(r"<[^>]+>", " ", s)


def load_maps():
    people = {}
    for f in MAPS:
        s = open(f, encoding="utf-8").read()
        for pid, name in re.findall(r"^\['([a-z0-9_]+)','([^']+)'", s, re.M):
            people.setdefault(name, []).append((f, pid))
    return people


def title(f):
    t = META.get(f, {}).get("title", f)
    return re.sub(r" — Лаборатория №\d+$", "", t)


def main():
    people = load_maps()
    pats = {n: pattern(n) for n in people}
    pages = sorted(f for f in glob.glob("*.html") if f.startswith(CONTENT))
    hits = {}  # (name) -> [(count, page)]
    per_page = {}
    for f in pages:
        txt = body_text(open(f, encoding="utf-8").read())
        for n, p in pats.items():
            c = len(p.findall(txt))
            if c:
                hits.setdefault(n, []).append((c, f))
                per_page.setdefault(f, []).append((c, n))

    # 1. карты
    for mf in MAPS:
        s = open(mf, encoding="utf-8").read()
        read = {}
        for n, locs in people.items():
            for f, pid in locs:
                if f != mf:
                    continue
                lst = sorted((x for x in hits.get(n, []) if x[0] >= MIN_MAP), reverse=True)[:MAX_MAP]
                if lst:
                    read[pid] = [[p, title(p)] for _, p in lst]
        block = ("<!-- %s:mapread -->\n<script>window.ARGMAP_READ=%s;</script>\n<!-- /%s:mapread -->\n"
                 % (MARK, json.dumps(read, ensure_ascii=False, separators=(",", ":")), MARK))
        s = re.sub(r"<!-- %s:mapread -->.*?<!-- /%s:mapread -->\n" % (MARK, MARK), "", s, flags=re.S)
        i = s.rfind("<script", 0, s.find("window.ARGMAP="))
        s = s[:i] + block + s[i:]
        open(mf, "w", encoding="utf-8").write(s)
        print("%s: у %d мыслителей есть материалы на сайте" % (mf, len(read)))

    # 2. материалы
    n_pages = 0
    for f in pages:
        s = open(f, encoding="utf-8").read()
        s = re.sub(r"<!-- %s:mapref -->.*?<!-- /%s:mapref -->\n" % (MARK, MARK), "", s, flags=re.S)
        lst = sorted((x for x in per_page.get(f, []) if x[0] >= MIN_PAGE), reverse=True)[:MAX_PAGE]
        if lst:
            links = []
            for _, n in lst:
                mf, pid = people[n][0]
                links.append('<a href="%s#p-%s" title="%s">%s</a>' % (mf, pid, escape(MAPS[mf]), escape(n)))
            block = ('<!-- %s:mapref -->\n<aside class="mapref" aria-label="На картах споров">'
                     '<span class="mapref-l">На картах споров</span>%s</aside>\n<!-- /%s:mapref -->\n'
                     % (MARK, "".join(links), MARK))
            j = s.rfind("</main>")
            s = s[:j] + block + s[j:]
            n_pages += 1
        open(f, "w", encoding="utf-8").write(s)
    print("материалов со ссылками на карты: %d" % n_pages)


if __name__ == "__main__":
    main()
