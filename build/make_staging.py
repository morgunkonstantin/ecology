#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Тестовая копия сайта на другом адресе (репозитории ecosite, ecology).

    python3 build/make_staging.py ../ecosite
    python3 build/make_staging.py ../ecology

Адрес копии берётся из имени папки: https://morgunkonstantin.github.io/<папка>/
(другой можно передать вторым аргументом).

Копирует в указанную папку все файлы сайта, которые есть в git
(закоммиченное и добавленное), кроме .github — чтобы с тестовой копии
не запускались проверки и не уходил дайджест в Telegram. Папку .git
в целевой папке не трогает, всё остальное в ней заменяет.

Что меняется в копии:
  • на каждой странице meta robots = noindex, nofollow, а canonical
    по-прежнему указывает на основной сайт — поисковики не примут копию
    за дубль;
  • внизу каждой страницы — плашка «Тестовая версия» со ссылкой на ту же
    страницу основного сайта;
  • в 404.html ссылки ведут внутрь тестовой копии;
  • robots.txt закрывает всё, README объясняет, что это за адрес.

Дальше в целевой папке: git add -A, коммит, push — и GitHub Pages
опубликует копию по адресу этого репозитория.
"""
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN = "https://morgunkonstantin.github.io/ecology-v2/"

BANNER = """<!-- ECO:STAGING -->
<div class="eco-staging" style="position:fixed;left:0;right:0;bottom:0;z-index:9999;background:#7a4f2e;color:#fff;font:400 13px/1.4 'Jost',sans-serif;padding:6px 16px;text-align:center;letter-spacing:.02em;">Тестовая версия сайта · <a href="%s" style="color:#fff;text-decoration:underline;">открыть эту страницу на основном сайте</a></div>
<style>body{padding-bottom:32px;}@media print{.eco-staging{display:none!important;}}</style>
<!-- /ECO:STAGING -->"""

README = """# ЭкоСознание — тестовая версия

Здесь, на {stage}, публикуется
тестовая копия сайта: правки, которые ещё не перенесены на основной адрес
https://morgunkonstantin.github.io/ecology-v2/ (репозиторий
`morgunkonstantin/ecology-v2`).

Копию собирает `build/make_staging.py` в репозитории `ecology-v2`. Все
страницы закрыты от индексации (`noindex`), canonical указывает на
основной сайт, внизу каждой страницы — плашка «Тестовая версия».
Правки делаются в `ecology-v2`, здесь файлы руками не меняют.
"""

ROBOTS = "User-agent: *\nDisallow: /\n"


def main(dst, stage=None):
    dst = os.path.abspath(dst)
    stage = stage or "https://morgunkonstantin.github.io/%s/" % os.path.basename(dst)
    if not os.path.isdir(os.path.join(dst, ".git")):
        sys.exit("нет git-репозитория в %s" % dst)
    files = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"],
                           cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")
    files = [f for f in files if f and not f.startswith(".github/") and os.path.isfile(os.path.join(ROOT, f))]

    for name in os.listdir(dst):
        if name == ".git":
            continue
        p = os.path.join(dst, name)
        shutil.rmtree(p) if os.path.isdir(p) and not os.path.islink(p) else os.remove(p)

    n = 0
    for f in files:
        out = os.path.join(dst, f)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if not f.endswith(".html") or "/" in f:
            shutil.copy2(os.path.join(ROOT, f), out)
            continue
        s = open(os.path.join(ROOT, f), encoding="utf-8").read()
        if re.search(r'<meta name="robots"[^>]*>', s):
            s = re.sub(r'<meta name="robots"[^>]*>', '<meta name="robots" content="noindex, nofollow">', s)
        else:
            s = s.replace("</head>", '<meta name="robots" content="noindex, nofollow">\n</head>', 1)
        if f == "404.html":
            s = s.replace('href="%s' % MAIN, 'href="%s' % stage)
        banner = BANNER % (MAIN + ("" if f in ("index.html", "404.html") else f))
        s = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + "\n" + banner, s, count=1)
        open(out, "w", encoding="utf-8").write(s)
        n += 1

    open(os.path.join(dst, "README.md"), "w", encoding="utf-8").write(README.format(stage=stage))
    open(os.path.join(dst, "robots.txt"), "w", encoding="utf-8").write(ROBOTS)
    print("тестовая копия: %d файлов, из них %d страниц → %s" % (len(files), n, dst))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "..", "ecosite"),
         sys.argv[2] if len(sys.argv) > 2 else None)
