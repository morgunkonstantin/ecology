#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Страница «Новое на сайте» (news.html) из журнала CHANGES.md.

Берёт записи вида «# Название (9 декабря 2026)» или «# Что изменено (тема, дата)»,
пропускает служебные (вёрстка, сборка, переезды, обложки — SKIP) и показывает
по каждой дату, заголовок и первый пункт, сокращённый до границы предложения.
Имена файлов вида `places.html` превращаются в ссылки с заголовком страницы,
остальные фрагменты кода убираются. Записи сгруппированы по месяцам.

Оболочка страницы берётся из about.html, как в make_paths.py.
Запуск из корня сайта:   python3 build/make_news.py
"""
import json, os, re
from datetime import date
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
META = json.load(open("build/pages.json", encoding="utf-8"))

MONTHS = "января февраля марта апреля мая июня июля августа сентября октября ноября декабря".split()
MONTHS_NOM = "Январь Февраль Март Апрель Май Июнь Июль Август Сентябрь Октябрь Ноябрь Декабрь".split()
SKIP = re.compile(r"вёрстк|сборк|README|исправлен|перенос|переезд|футер|крошк|колонк|подпис|"
                  r"обложк|«Читать дальше»|структур|из ecosite|дерев[оа] материалов|аудит|лоск|рубричн|кнопк|"
                  r"удален|→|GitHub|Обновлено|ширин|плашк|Дерево:", re.I)
MAXLEN = 330

STYLE = """
<style>
.nw-hero{padding:9rem 4rem 2rem;max-width:900px;margin:0 auto;}
.nw-tag{font-size:.72rem;letter-spacing:.2em;text-transform:uppercase;color:var(--moss);margin-bottom:1.4rem;}
.nw-hero h1{font-family:'Cormorant Garamond',serif;font-size:clamp(2.4rem,5vw,3.8rem);font-weight:300;line-height:1.05;margin-bottom:1.4rem;}
.nw-hero h1 em{font-style:italic;color:var(--moss);}
.nw-lead{font-size:.98rem;line-height:1.9;color:var(--ink-light);max-width:620px;}
.nw-lead a{color:var(--moss);}
.nw-body{max-width:900px;margin:0 auto;padding:1rem 4rem 6rem;}
.nw-month{font-family:'Cormorant Garamond',serif;font-size:2rem;font-weight:300;margin:4rem 0 1rem;padding-top:2rem;border-top:1px solid rgba(74,124,89,.22);}
.nw-month:first-child{margin-top:2rem;}
.nw-item{display:grid;grid-template-columns:110px 1fr;gap:1.4rem;padding:1.3rem 0;border-bottom:1px solid rgba(74,124,89,.1);}
.nw-date{font-size:.66rem;letter-spacing:.16em;text-transform:uppercase;color:var(--sage-text);padding-top:.45rem;}
.nw-item h3{font-family:'Cormorant Garamond',serif;font-size:1.45rem;font-weight:400;line-height:1.25;margin:0 0 .45rem;color:var(--ink);}
.nw-item p{font-size:.93rem;line-height:1.75;color:var(--ink-light);margin:0;}
.nw-item p a{color:var(--moss);text-decoration:none;border-bottom:1px solid rgba(74,124,89,.35);}
.nw-item p a:hover{border-bottom-color:var(--moss);}
.nw-more{margin-top:3rem;font-size:.9rem;color:var(--ink-light);}
.nw-more a{color:var(--moss);}
@media(max-width:720px){.nw-hero{padding:7rem 1.5rem 1.5rem;}.nw-body{padding:0 1.5rem 4rem;}
  .nw-item{grid-template-columns:1fr;gap:.3rem;}.nw-date{padding-top:0;}}
</style>
"""


def parse():
    text = open("CHANGES.md", encoding="utf-8").read()
    out = []
    for block in re.split(r"\n(?=# )", "\n" + text):
        m = re.match(r"\s*# (.+?) \((?:(.+), )?(\d{1,2}) ([а-я]+) (\d{4})\)\s*$", block.lstrip("\n").split("\n", 1)[0])
        if not m or m.group(4) not in MONTHS:
            continue
        title = m.group(1)
        if title.startswith("Что добавлено (") and title.endswith(")"):
            title = title[len("Что добавлено ("):-1]
            title = title[0].upper() + title[1:]
        if title in ("Что изменено", "Что добавлено", "Обновлено") and m.group(2):
            title = m.group(2)[0].upper() + m.group(2)[1:]
        elif m.group(2):
            title = "%s (%s)" % (title, m.group(2))
        if SKIP.search(title):
            continue
        d = date(int(m.group(5)), MONTHS.index(m.group(4)) + 1, int(m.group(3)))
        first = re.search(r"^- (.+(?:\n(?![ \t]*(?:[-*]|\d+\.) |#|\s*\n).+)*)", block, re.M)
        if not first:
            continue
        out.append((d, title, re.sub(r"\s*\n\s*", " ", first.group(1))))
    return out


def inline(md):
    """Markdown одного пункта → HTML: ссылки на страницы вместо имён файлов."""
    md = md.replace("**", "")
    # `файл.html` — «Название» → одна ссылка на «Название»
    def one(m):
        f = m.group(1)
        return ("\x00%s\x01%s\x02" % (f, m.group(2))) if f in META else m.group(2)
    md = re.sub(r"`([\w.-]+\.html)`\s+—\s+(«[^»]+»)", one, md)
    parts = re.split(r"(`[^`]+`)", md)
    html = []
    for p in parts:
        if p.startswith("`"):
            f = p.strip("`")
            if f in META and os.path.exists(f):
                html.append('<a href="%s">%s</a>' % (f, escape(META[f]["title"])))
            continue
        p = escape(p, quote=False)
        p = re.sub(r"\x00(.+?)\x01(.+?)\x02", r'<a href="\1">\2</a>', p)
        p = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', p)
        html.append(p)
    s = "".join(html)
    s = re.sub(r"\s+—\s+(?=«|<a )", " — ", s)
    s = re.sub(r"\(\s*\)|\s+(?=[,.;:)])", "", s)
    s = re.sub(r"страница\s+—\s+(<a )", r"страница \1", s)
    return re.sub(r"\s{2,}", " ", s).strip()


def shorten(html):
    plain = re.sub(r"<[^>]+>", "", html)
    if len(plain) <= MAXLEN:
        return html.rstrip(":") + ("." if html.endswith(":") else "")
    # обрезаем по концу предложения, не разрывая теги
    cut, n, i = None, 0, 0
    while i < len(html):
        if html[i] == "<":
            i = html.index(">", i) + 1
            continue
        n += 1
        if html[i] in ".!?" and n > 120 and (i + 1 == len(html) or html[i + 1] == " ") and not re.search(r"(?:\b[а-яa-z]|\d)\.$", html[max(0, i - 2):i + 1]):
            cut = i + 1
            if n > MAXLEN * .6:
                break
        if n > MAXLEN:
            break
        i += 1
    if cut is None:
        cut = i
        frag = html[:cut].rsplit(" ", 1)[0].rstrip(",;:—–") + "…"
    else:
        frag = html[:cut]
    # закрыть незакрытую ссылку
    if frag.count("<a ") > frag.count("</a>"):
        frag += "</a>"
    return frag


def build():
    items = parse()
    shell = open("about.html", encoding="utf-8").read()
    a = shell.find('<main id="content" tabindex="-1">') + len('<main id="content" tabindex="-1">')
    b = shell.find("</main>")
    pre, post = shell[:a], shell[b:]
    pre = re.sub(r"<!-- ECO:MANAGED:head -->.*?<!-- /ECO:MANAGED:head -->\n?", "", pre, flags=re.S)
    T = "Новое на сайте"
    D = "Что появилось на «ЭкоСознании»: новые материалы, карты, калькуляторы и инструменты — по месяцам, с короткими пояснениями."
    pre = re.sub(r"<title>.*?</title>", "<title>%s — ЭкоСознание</title>" % T, pre, flags=re.S)
    for attr, val in [('name="description"', D), ('property="og:title"', T), ('name="twitter:title"', T),
                      ('property="og:description"', D), ('name="twitter:description"', D)]:
        pre = re.sub(r'<meta %s content="[^"]*"' % attr, '<meta %s content="%s"' % (attr, val), pre)
    pre = pre.replace("</head>", STYLE + "</head>", 1)

    out = ['\n<section class="nw-hero">\n  <div class="nw-tag">Журнал</div>\n'
           '  <h1>Новое <em>на сайте</em></h1>\n'
           '  <p class="nw-lead">Что появилось и что изменилось — коротко, по месяцам. '
           'Новые тексты по порядку выхода — в <a href="contents.html">оглавлении</a> '
           'и в <a href="feed.xml">RSS</a>.</p>\n</section>\n\n<div class="nw-body">\n']
    month = None
    for d, title, first in items:
        if (d.year, d.month) != month:
            month = (d.year, d.month)
            out.append('  <h2 class="nw-month">%s %d</h2>\n' % (MONTHS_NOM[d.month - 1], d.year))
        out.append('  <article class="nw-item">\n    <div class="nw-date"><time datetime="%s">%d %s</time></div>\n'
                   '    <div>\n      <h3>%s</h3>\n      <p>%s</p>\n    </div>\n  </article>\n'
                   % (d.isoformat(), d.day, MONTHS[d.month - 1], escape(title, quote=False), shorten(inline(first))))
    out.append('  <p class="nw-more">Подробный технический журнал изменений — в файле CHANGES.md в репозитории сайта.</p>\n</div>\n')
    open("news.html", "w", encoding="utf-8").write(pre + "".join(out) + post)
    META["news.html"] = {"title": T, "title_full": T + " — ЭкоСознание", "description": D, "kind": "page"}
    json.dump(META, open("build/pages.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("news.html: %d записей" % len(items))


if __name__ == "__main__":
    build()
