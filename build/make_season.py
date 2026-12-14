#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Сезонная подборка на главной: «Сейчас, зимой / весной / летом / осенью».

В index.html после блока «Свежее» ставится блок ECO:MANAGED:season с четырьмя
подборками по шесть материалов. Видна подборка текущего сезона: при сборке
открыта та, что соответствует дате сборки, а скрипт в браузере переключает её
по дате читателя — поэтому подборка меняется сама, без пересборки.

Карточки — не класса .fc, чтобы не влиять на порядок RSS (make_feeds.py
берёт его из блока «Свежее»). Подборки правятся в SEASONS.
Запуск:   python3 build/make_season.py
"""
import json, os, re
from datetime import date
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
META = json.load(open("build/pages.json", encoding="utf-8"))
MARK = "ECO:MANAGED"

SEASONS = [
    ("winter", (12, 1, 2), "зимой", "Тепло, свет и <em>зимний помидор</em>",
     "Тёмное время года — время считать тепло: откуда оно берётся в доме и куда уходит, "
     "чем мы дышим, когда топятся печи, и почему помидор в январе стоит планете дороже, чем кажется.",
     ["essay-passive-heating.html", "essay-hot-water.html", "thing-tomato.html",
      "essay-heritage-buildings.html", "essay-clean-air.html", "essay-morning-light.html"]),
    ("spring", (3, 4, 5), "весной", "Почва, сад и <em>талая вода</em>",
     "Сходит снег, просыпается почва — время думать о том, что под ногами: компост, грибница, "
     "дождевая вода и сад, которому не нужен шланг.",
     ["essay-living-soil.html", "essay-dacha-compost.html", "essay-mycorrhiza.html",
      "essay-rainwater.html", "essay-water-wise-garden.html", "essay-forest-activism.html"]),
    ("summer", (6, 7, 8), "летом", "Жара, дорога и <em>лес</em>",
     "Лето — это и отпуск, и жара: как охладить дом без кондиционера, как пережить зной, "
     "как ездить, не оставляя следа, и зачем идти в лес не только за грибами.",
     ["essay-passive-cooling.html", "essay-heat-health.html", "essay-leave-no-trace.html",
      "essay-slow-travel.html", "essay-flight-carbon.html", "essay-forest-medicine.html"]),
    ("autumn", (9, 10, 11), "осенью", "Урожай, компост и <em>школа</em>",
     "Осень — сезон урожая и возвращения: куда девать листья и очистки, почему треть еды "
     "выбрасывается, что едят по сезону и как учиться под открытым небом.",
     ["essay-seasonal-food.html", "number-third.html", "essay-compost-return.html",
      "essay-apartment-compost.html", "essay-outdoor-school.html", "essay-eco-trail.html"]),
]

STYLE = """<style>
.ss-block{padding:6rem 4rem;background:var(--cream);}
.ss-head{display:flex;align-items:flex-end;justify-content:space-between;gap:2rem;margin-bottom:2.6rem;}
.ss-tag{font-size:.68rem;letter-spacing:.2em;text-transform:uppercase;color:var(--sage-text);margin-bottom:.9rem;}
.ss-title{font-family:'Cormorant Garamond',serif;font-size:clamp(2rem,4vw,3rem);font-weight:300;line-height:1.1;color:var(--ink);}
.ss-title em{font-style:italic;color:var(--moss);}
.ss-lead{max-width:440px;font-size:.88rem;line-height:1.8;color:var(--ink-light);}
.ss-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:1px;background:rgba(74,124,89,.15);border:1px solid rgba(74,124,89,.15);}
.ss-card{background:var(--paper);padding:0 0 1.6rem;text-decoration:none;color:inherit;display:flex;flex-direction:column;gap:.7rem;transition:background .25s;}
.ss-card:hover{background:#fff;}
.ss-card .card-thumb{width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;display:block;margin:0 0 .4rem;}
.ss-kind,.ss-name,.ss-desc{padding:0 1.5rem;}
.ss-kind{font-size:.64rem;letter-spacing:.18em;text-transform:uppercase;color:var(--sage-text);}
.ss-name{font-family:'Cormorant Garamond',serif;font-size:1.3rem;line-height:1.25;color:var(--ink);}
.ss-desc{font-size:.82rem;line-height:1.7;color:var(--ink-light);}
.ss-season[hidden]{display:none;}
@media(max-width:960px){.ss-grid{grid-template-columns:repeat(2,1fr);}.ss-head{flex-direction:column;align-items:flex-start;}}
@media(max-width:640px){.ss-block{padding:4rem 1.5rem;}.ss-grid{grid-template-columns:1fr;}}
</style>
"""

JS = """<script>
(function(){var m=new Date().getMonth()+1,s=document.querySelectorAll('.ss-season');
for(var i=0;i<s.length;i++){var on=(','+s[i].getAttribute('data-months')+',').indexOf(','+m+',')>=0;
if(on)s[i].removeAttribute('hidden');else s[i].setAttribute('hidden','');}})();
</script>
"""


def kind_of(f):
    return ("Лаборатория" if f.startswith("lab-") else "Ревизия" if f.startswith("revision-") else
            "Биография вещи" if f.startswith("thing-") else "Одно число" if f.startswith("number-") else
            "Место" if f.startswith("place-") else "Эссе")


def short(t, n=130):
    t = re.sub(r"\s+", " ", t).strip()
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(",;:—–") + "…"


def card(f):
    m = META[f]
    thumb = m.get("og_image", "").replace("-og.jpg", "-thumb.webp")
    img = ('<img class="card-thumb" src="%s" width="640" height="360" alt="" loading="lazy" decoding="async">' % thumb
           if thumb and os.path.exists(thumb) else "")
    kind = kind_of(f) + (" · " + m["section_title"] if m.get("section_title") else "")
    return ('      <a href="%s" class="ss-card">%s\n        <div class="ss-kind">%s</div>\n'
            '        <div class="ss-name">%s</div>\n        <p class="ss-desc">%s</p>\n      </a>\n'
            % (f, img, escape(kind), escape(m["title"]), escape(short(m.get("description", "")))))


def block(today):
    out = ["<!-- %s:season -->\n" % MARK, STYLE, '<section class="ss-block" id="season" aria-label="Сезонная подборка">\n']
    for key, months, when, title, lead, files in SEASONS:
        missing = [f for f in files if f not in META or not os.path.exists(f)]
        assert not missing, missing
        hid = "" if today.month in months else " hidden"
        out.append('  <div class="ss-season" data-months="%s"%s>\n' % (",".join(map(str, months)), hid))
        out.append('    <div class="ss-head">\n      <div>\n        <div class="ss-tag">Читать сейчас, %s</div>\n'
                   '        <h2 class="ss-title">%s</h2>\n      </div>\n      <p class="ss-lead">%s</p>\n    </div>\n'
                   % (when, title, escape(lead)))
        out.append('    <div class="ss-grid">\n' + "".join(card(f) for f in files) + "    </div>\n  </div>\n")
    out.append("</section>\n")
    out.append(JS)
    out.append("<!-- /%s:season -->\n" % MARK)
    return "".join(out)


def main():
    s = open("index.html", encoding="utf-8").read()
    s2 = re.sub(r"<!-- %s:season -->.*?<!-- /%s:season -->\n\n?" % (MARK, MARK), "", s, flags=re.S)
    i = s2.find('<section class="fresh-block" id="latest">')
    j = s2.find("</section>", i) + len("</section>\n")
    assert i > 0
    s2 = s2[:j] + "\n" + block(date.today()) + s2[j:]
    if s2 != s:
        open("index.html", "w", encoding="utf-8").write(s2)
    print("season: 4 подборки по 6 материалов")


if __name__ == "__main__":
    main()
