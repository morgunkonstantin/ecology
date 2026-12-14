#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Единый формат источников и страница «Библиография» (bibliography.html).

1. В каждом материале находит списки источников <ol class="src-list"> и приводит
   записи к одному виду: автор (или организация) в начале записи выделен
   <span class="src-a">…</span> — там, где выделения ещё не было и автора
   удалось уверенно распознать. Списку ставится якорь id="src" (если его нет),
   после списка — строка-ссылка на библиографию (блок ECO:MANAGED:biblink).
2. Собирает все записи сайта в bibliography.html: по алфавиту (сначала кириллица,
   потом латиница), с указателем букв, поиском и списком материалов, где источник
   цитируется. Одна и та же работа из разных материалов склеивается в одну запись
   (ключ — фамилия первого автора, год и первые слова названия).

Запуск из корня сайта:   python3 build/make_biblio.py
"""
import glob, json, os, re
from html import escape, unescape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
META = json.load(open("build/pages.json", encoding="utf-8"))
MARK = "ECO:MANAGED"
OUT = "bibliography.html"

U = r"A-ZА-ЯЁÀ-ÖØ-ÞĀ-Ž"          # заглавные
L = r"a-zа-яёß-öø-ÿā-ž'’"         # строчные
SURNAME = r"(?:(?:van|von|de|der|da|di|du|le|la)\s)?[%s][%s]+(?:[-‐][%s]?[%s]+)*" % (U, L, U, L)
INIT = r"(?:[%s][%s]?\.[\s-]?){1,3}" % (U, L)
PERSON = r"%s\s%s" % (SURNAME, INIT)
AUTHORS = re.compile(r"^(%s(?:,\s*%s)*(?:,?\s*(?:et al\.|и др\.))?)" % (PERSON, PERSON))
YEAR = re.compile(r"(?<!\d)(1[5-9]\d\d|20[0-2]\d)(?!\d)")


def txt(x):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", "", x))).strip()


def split_author(li):
    """(автор, остальное HTML) — автор как текст, или (None, li)."""
    m = re.match(r'\s*<span class="src-a">(.*?)</span>\s*(.*)$', li, re.S)
    if m:
        return txt(m.group(1)), m.group(2).strip()
    if li.lstrip().startswith("<"):
        return None, li
    m = AUTHORS.match(li.strip())
    if m:
        a = m.group(1).rstrip(" ,")
        return a, li.strip()[len(m.group(1)):].lstrip(" ,")
    return None, li


def sort_key(author, text):
    head = (author or text).lstrip("«»\"'(— ")
    first = head[:1].upper()
    cyr = "А" <= first <= "Я" or first == "Ё"
    return (0 if cyr else 1, head.lower().replace("ё", "е"))


def dedupe_key(author, rest):
    sur = re.split(r"[\s,]", (author or txt(rest)).strip())[0].lower()
    t = txt(rest)
    y = YEAR.search(txt((author or "") + " " + t))
    words = [w for w in re.findall(r"[\w’']+", t.lower()) if not w.isdigit() and len(w) > 2][:4]
    return (sur, y.group(1) if y else "", " ".join(words))


def pass_pages():
    entries = {}      # ключ → {author, rest, pages}
    changed = 0
    for f in sorted(glob.glob("*.html")):
        if f == OUT:
            continue
        s = orig = open(f, encoding="utf-8").read()
        s = re.sub(r"\n?<!-- %s:biblink -->.*?<!-- /%s:biblink -->" % (MARK, MARK), "", s, flags=re.S)
        found = False

        def fix_list(m):
            nonlocal found
            found = True
            open_tag, body = m.group(1), m.group(2)
            if 'id="' not in open_tag:
                open_tag = open_tag.replace('<ol class="src-list"', '<ol class="src-list" id="src"', 1)

            def fix_li(lm):
                a, rest = split_author(lm.group(2))
                key = dedupe_key(a, rest)
                e = entries.setdefault(key, {"author": a, "rest": rest, "pages": []})
                if f not in e["pages"]:
                    e["pages"].append(f)
                if a and '<span class="src-a">' not in lm.group(2):
                    return '%s<span class="src-a">%s</span> %s</li>' % (lm.group(1), escape(a, quote=False), rest)
                return lm.group(0)

            body = re.sub(r"(<li[^>]*>)(.*?)</li>", fix_li, body, flags=re.S)
            return open_tag + body + "</ol>"

        s = re.sub(r'(<ol class="src-list"[^>]*>)(.*?)</ol>', fix_list, s, flags=re.S)
        if found:
            # ссылка на библиографию — сразу после первого списка источников
            i = s.find("</ol>", s.find('<ol class="src-list"')) + len("</ol>")
            s = s[:i] + ('\n<!-- %s:biblink -->\n<p class="src-all"><a href="%s">Все источники сайта — '
                         'в библиографии</a></p>\n<!-- /%s:biblink -->' % (MARK, OUT, MARK)) + s[i:]
        if s != orig:
            open(f, "w", encoding="utf-8").write(s)
            changed += 1
    return entries, changed


STYLE = """
<style>
.bb-hero{padding:9rem 4rem 2rem;max-width:1000px;margin:0 auto;}
.bb-tag{font-size:.72rem;letter-spacing:.2em;text-transform:uppercase;color:var(--moss);margin-bottom:1.4rem;}
.bb-hero h1{font-family:'Cormorant Garamond',serif;font-size:clamp(2.4rem,5vw,3.8rem);font-weight:300;line-height:1.05;margin-bottom:1.4rem;}
.bb-hero h1 em{font-style:italic;color:var(--moss);}
.bb-lead{font-size:.98rem;line-height:1.9;color:var(--ink-light);max-width:640px;}
.bb-tools{max-width:1000px;margin:0 auto;padding:1.5rem 4rem 0;display:flex;flex-wrap:wrap;gap:1rem 2rem;align-items:center;}
.bb-tools input{flex:1 1 260px;font:inherit;font-size:.95rem;padding:.7rem 1rem;border:1px solid rgba(74,124,89,.3);border-radius:4px;background:var(--paper);color:var(--ink);}
.bb-count{font-size:.8rem;color:var(--sage-text);}
.bb-abc{max-width:1000px;margin:1.2rem auto 0;padding:0 4rem;display:flex;flex-wrap:wrap;gap:.25rem;}
.bb-abc a{min-width:2rem;text-align:center;padding:.3rem .4rem;font-family:'Cormorant Garamond',serif;font-size:1.1rem;color:var(--moss);text-decoration:none;border:1px solid rgba(74,124,89,.15);border-radius:3px;}
.bb-abc a:hover{background:rgba(74,124,89,.08);}
.bb-abc .sep{width:1rem;border:0;}
.bb-body{max-width:1000px;margin:0 auto;padding:1rem 4rem 6rem;}
.bb-letter{font-family:'Cormorant Garamond',serif;font-size:2.2rem;font-weight:300;color:var(--moss);margin:3rem 0 .6rem;padding-top:1.4rem;border-top:1px solid rgba(74,124,89,.2);}
.bb-list{list-style:none;margin:0;padding:0;}
.bb-item{padding:.85rem 0;border-bottom:1px solid rgba(74,124,89,.1);font-size:.93rem;line-height:1.7;color:var(--ink);}
.bb-item .src-a{font-weight:500;}
.bb-item a{color:var(--moss);}
.bb-where{display:block;margin-top:.3rem;font-size:.78rem;color:var(--sage-text);}
.bb-where a{color:var(--moss);text-decoration:none;border-bottom:1px solid rgba(74,124,89,.3);margin-right:.2rem;}
.bb-where a:hover{border-bottom-color:var(--moss);}
.bb-empty{display:none;padding:2rem 0;color:var(--ink-light);}
@media(max-width:720px){.bb-hero{padding:7rem 1.5rem 1.5rem;}.bb-tools,.bb-abc,.bb-body{padding-left:1.5rem;padding-right:1.5rem;}}
</style>
"""

JS = """<script>
(function(){var q=document.getElementById('bbQ'),items=document.querySelectorAll('.bb-item'),
heads=document.querySelectorAll('.bb-group'),cnt=document.getElementById('bbCount'),empty=document.getElementById('bbEmpty'),total=items.length;
function norm(s){return s.toLowerCase().replace(/ё/g,'е');}
var texts=[];for(var i=0;i<items.length;i++)texts.push(norm(items[i].textContent));
q.addEventListener('input',function(){var v=norm(q.value.trim()),n=0;
for(var i=0;i<items.length;i++){var on=!v||texts[i].indexOf(v)>=0;items[i].hidden=!on;if(on)n++;}
for(var j=0;j<heads.length;j++){heads[j].hidden=!heads[j].querySelector('.bb-item:not([hidden])');}
cnt.textContent=v?('Найдено: '+n+' из '+total):('Всего источников: '+total);empty.style.display=n?'none':'block';});})();
</script>
"""


def page_link(f):
    t = META.get(f, {}).get("title", f)
    return '<a href="%s#src">%s</a>' % (f, escape(t))


def build_page(entries):
    items = sorted(entries.values(), key=lambda e: sort_key(e["author"], txt(e["rest"])))
    groups, order = {}, []
    for e in items:
        head = (e["author"] or txt(e["rest"])).lstrip("«»\"'(— ")
        letter = head[:1].upper().replace("Ё", "Е")
        if not re.match(r"[%s]" % U, letter):
            letter = "#"
        if letter not in groups:
            groups[letter] = []
            order.append(letter)
        groups[letter].append(e)

    shell = open("about.html", encoding="utf-8").read()
    a = shell.find('<main id="content" tabindex="-1">') + len('<main id="content" tabindex="-1">')
    b = shell.find("</main>")
    pre, post = shell[:a], shell[b:]
    pre = re.sub(r"<!-- ECO:MANAGED:head -->.*?<!-- /ECO:MANAGED:head -->\n?", "", pre, flags=re.S)
    T = "Библиография"
    n_pages = len({p for e in items for p in e["pages"]})
    D = ("Все источники «ЭкоСознания» в одном списке: %d книг, статей и докладов из %d материалов — "
         "по алфавиту, с поиском и ссылками на тексты, где они цитируются." % (len(items), n_pages))
    pre = re.sub(r"<title>.*?</title>", "<title>%s — ЭкоСознание</title>" % T, pre, flags=re.S)
    for attr, val in [('name="description"', D), ('property="og:title"', T), ('name="twitter:title"', T),
                      ('property="og:description"', D), ('name="twitter:description"', D)]:
        pre = re.sub(r'<meta %s content="[^"]*"' % attr, '<meta %s content="%s"' % (attr, val), pre)
    pre = pre.replace("</head>", STYLE + "</head>", 1)

    abc = []
    prev_cyr = None
    for L_ in order:
        cyr = "А" <= L_ <= "Я"
        if prev_cyr is True and not cyr:
            abc.append('<span class="sep" aria-hidden="true"></span>')
        prev_cyr = cyr
        abc.append('<a href="#bb-%s">%s</a>' % ("num" if L_ == "#" else L_, L_))

    out = ['\n<section class="bb-hero">\n  <div class="bb-tag">Источники</div>\n'
           '  <h1>Библио<em>графия</em></h1>\n'
           '  <p class="bb-lead">Всё, на что опираются тексты сайта: %d книг, статей, докладов и баз данных '
           'из %d материалов. По алфавиту — сначала кириллица, потом латиница. Под каждой записью — '
           'материалы, где она цитируется; если работа нужна нескольким текстам, она указана один раз.</p>\n'
           '</section>\n' % (len(items), n_pages),
           '<div class="bb-tools">\n  <input id="bbQ" type="search" placeholder="Автор, название, год" '
           'aria-label="Поиск по библиографии">\n  <span class="bb-count" id="bbCount" aria-live="polite">'
           'Всего источников: %d</span>\n</div>\n' % len(items),
           '<nav class="bb-abc" aria-label="Алфавитный указатель">%s</nav>\n<div class="bb-body">\n' % "".join(abc)]
    for L_ in order:
        out.append('  <section class="bb-group" aria-labelledby="bb-%s">\n    <h2 class="bb-letter" id="bb-%s">%s</h2>\n'
                   '    <ul class="bb-list">\n' % (("num" if L_ == "#" else L_,) * 2 + (L_,)))
        for e in groups[L_]:
            a = ('<span class="src-a">%s</span>%s' % (escape(e["author"], quote=False),
                  "" if re.match(r"[.,;:)]", e["rest"]) else " ")) if e["author"] else ""
            where = " ".join(page_link(p) for p in e["pages"])
            out.append('      <li class="bb-item">%s%s<span class="bb-where">Где: %s</span></li>\n' % (a, e["rest"], where))
        out.append("    </ul>\n  </section>\n")
    out.append('  <p class="bb-empty" id="bbEmpty">Ничего не нашлось.</p>\n</div>\n')
    out.append(JS)
    open(OUT, "w", encoding="utf-8").write(pre + "".join(out) + post)
    META[OUT] = {"title": T, "title_full": T + " — ЭкоСознание", "description": D, "kind": "page"}
    json.dump(META, open("build/pages.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return len(items), n_pages


def main():
    entries, changed = pass_pages()
    n, pages = build_page(entries)
    with_author = sum(1 for e in entries.values() if e["author"])
    print("biblio: %d источников из %d материалов (с автором — %d), изменено страниц: %d"
          % (n, pages, with_author, changed))
    import sys
    sys.path.insert(0, os.path.join(ROOT, "build"))
    import patch_pages
    patch_pages.patch(OUT)


if __name__ == "__main__":
    main()
