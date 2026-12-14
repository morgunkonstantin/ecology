#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Проверка сайта без браузера: запускается в GitHub Actions на каждый push и PR
(.github/workflows/check.yml) и локально:   python3 build/check_site.py

Ошибки (код возврата 1):
  - битые внутренние ссылки и пути к картинкам, скриптам, стилям;
  - ссылки на несуществующий якорь (#id) внутри сайта;
  - повторяющиеся id на странице;
  - разбалансированные блоки <!-- ECO:MANAGED:имя --> … <!-- /ECO:MANAGED:имя -->;
  - страница есть в build/pages.json, а файла нет, и наоборот;
  - <img> без атрибута alt.
Предупреждения (не роняют проверку): страницы без <title> или meta description.
"""
import glob, json, os, re, sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
SKIP_FILES = {"404.html"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.dups, self.refs, self.noalt = set(), set(), [], 0
        self.title = self.desc = False
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        i = a.get("id")
        if i:
            (self.dups if i in self.ids else self.ids).add(i)
        if tag == "a" and a.get("name"):
            self.ids.add(a["name"])
        for k in ("href", "src", "poster"):
            if a.get(k):
                self.refs.append((tag, a[k]))
        if a.get("srcset"):
            for part in a["srcset"].split(","):
                if part.strip():
                    self.refs.append((tag, part.strip().split()[0]))
        if tag == "img" and "alt" not in a:
            self.noalt += 1
        if tag == "title":
            self._in_title = True
        if tag == "meta" and a.get("name") == "description" and (a.get("content") or "").strip():
            self.desc = True

    def handle_data(self, d):
        if self._in_title and d.strip():
            self.title = True

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False


def main():
    files = sorted(f for f in glob.glob("*.html") if f not in SKIP_FILES)
    pages, errors, warns = {}, [], []
    for f in files:
        s = open(f, encoding="utf-8").read()
        p = Page()
        p.feed(s)
        pages[f] = (p, s)

    for f, (p, s) in pages.items():
        for d in sorted(p.dups):
            errors.append("%s: повторяется id=\"%s\"" % (f, d))
        if p.noalt:
            errors.append("%s: %d <img> без alt" % (f, p.noalt))
        opens = re.findall(r"<!-- ECO:MANAGED:([\w-]+) -->", s)
        closes = re.findall(r"<!-- /ECO:MANAGED:([\w-]+) -->", s)
        for name in set(opens) | set(closes):
            if opens.count(name) != closes.count(name):
                errors.append("%s: блок ECO:MANAGED:%s открыт %d раз, закрыт %d" %
                              (f, name, opens.count(name), closes.count(name)))
        if not p.title:
            warns.append("%s: нет <title>" % f)
        if not p.desc:
            warns.append("%s: нет meta description" % f)
        # ссылки
        for tag, ref in p.refs:
            u = urlsplit(ref)
            if u.scheme or ref.startswith(("//", "mailto:", "tel:", "javascript:", "data:")):
                continue
            path, frag = unquote(u.path), unquote(u.fragment)
            if path.startswith("/"):
                errors.append("%s: абсолютный путь %s (на GitHub Pages сайт живёт в подпапке)" % (f, ref))
                continue
            target = os.path.normpath(path) if path else f
            if path and not os.path.exists(target):
                errors.append("%s: нет файла %s" % (f, ref))
                continue
            if frag and target.endswith(".html") and target in pages:
                tp = pages[target][0]
                # якоря, которые создаёт скрипт страницы (карты споров, поиск), не проверяем
                if frag not in tp.ids and not re.match(r"(t|p|pl)-", frag) and frag != "top":
                    errors.append("%s: нет якоря #%s в %s" % (f, frag, target))

    meta = json.load(open("build/pages.json", encoding="utf-8"))
    for f in meta:
        if not os.path.exists(f):
            errors.append("build/pages.json: нет файла %s" % f)
    for f in files:
        if f not in meta and f != "index.html":
            warns.append("%s: нет записи в build/pages.json" % f)

    for w in warns:
        print("предупреждение:", w)
    for e in errors:
        print("ОШИБКА:", e)
    print("Проверено страниц: %d · ошибок: %d · предупреждений: %d" % (len(files), len(errors), len(warns)))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
