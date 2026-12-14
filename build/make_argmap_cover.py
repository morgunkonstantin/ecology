#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ЭкоСознание — исходник обложки для карты споров (map-*.html).

Рисует по данным window.ARGMAP со страницы дуги над линией времени:
зелёные — согласие, красные — спор; точки — тезисы, цвет точки — группа
(«Позиция», «Подход», «Наука» и т. п.), засечки — границы эпох.
Результат — картинка 2000×666 для build/make_cover.py.

    python3 build/make_argmap_cover.py map-growth.html /путь/к/исходнику.png
    python3 build/make_cover.py /путь/к/исходнику.png map-growth.html --name growth-map --alt "…"
"""
import json
import re
import subprocess
import sys

from PIL import Image, ImageDraw

W, H, SS = 2000, 666, 3
BG, AG, DI, AXIS = (250, 246, 239), (74, 124, 89), (192, 86, 69), (28, 43, 30)
DOTS = [(28, 43, 30), (74, 124, 89), (196, 148, 70), (91, 143, 168), (181, 84, 60)]


def load(page):
    s = open(page, encoding="utf-8").read()
    i = s.find("window.ARGMAP=")
    j = s.find("</script>", i)
    js = "global.window={};" + s[i:j] + ";process.stdout.write(JSON.stringify(window.ARGMAP))"
    return json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)


def main(page, out):
    C = load(page)
    groups = [g[0] for g in (C.get("groups") or {}).get("list", []) if g[0] != "all"]
    order, era_start, grp = [], [], {}
    last_era = None
    for r in C["P"]:
        if r[3] != last_era:
            era_start.append(len(order))
            last_era = r[3]
        for i in range(len(r[4])):
            tid = r[0] + str(i + 1)
            order.append(tid)
            g = r[5] if len(r) > 5 else ""
            grp[tid] = groups.index(g) if g in groups else 0
    n = len(order)
    x0, x1, base = 70 * SS, (W - 70) * SS, (H - 70) * SS
    X = {t: x0 + (x1 - x0) * k / max(1, n - 1) for k, t in enumerate(order)}
    im = Image.new("RGB", (W * SS, H * SS), BG)
    d = ImageDraw.Draw(im, "RGBA")
    links = [l.split() for l in C["L"].strip().split("\n")]
    hmax = base - 40 * SS
    span = x1 - x0
    for a, b, k in sorted(links, key=lambda l: -abs(X[l[0]] - X[l[1]])):
        xa, xb = sorted((X[a], X[b]))
        r = (xb - xa) / 2
        h = min(hmax, r * 1.0) if r > 0 else 0
        h = max(h, 12 * SS)
        col = (AG if k == "+" else DI) + (150,)
        d.arc([xa, base - h, xb, base + h], 180, 360, fill=col, width=int(2.2 * SS))
    d.line([x0 - 20 * SS, base, x1 + 20 * SS, base], fill=AXIS + (200,), width=int(1.5 * SS))
    for k in era_start:
        x = X[order[k]] - (span / max(1, n - 1)) / 2 if k else x0 - 8 * SS
        d.line([x, base + 10 * SS, x, base + 30 * SS], fill=AXIS + (220,), width=int(1.5 * SS))
    for t in order:
        c = DOTS[grp[t] % len(DOTS)]
        rr = 4.5 * SS
        d.ellipse([X[t] - rr, base - rr, X[t] + rr, base + rr], fill=c)
    im.resize((W, H), Image.LANCZOS).save(out)
    print(out, n, "тезисов,", len(links), "связей")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
