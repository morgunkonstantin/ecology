#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ЭкоСознание — карта мест (places.html).

Места России и соседних стран, о которых на сайте есть история: точка на карте,
две-три фразы и ссылки на материалы. Подложка — build/places-base.json
(контуры Natural Earth, собираются редко скриптом build/geo/make_places_base.js);
точки пересчитываются здесь той же равновеликой конической проекцией.

Кроме страницы скрипт ставит строку «На карте мест» (блок ECO:MANAGED:placelink)
в конец каждого материала, на который ссылается место.

Чтобы добавить место — допишите его в PLACES: координаты, тип, текст, ссылки.

Запуск из корня сайта:   python3 build/make_places.py
"""

import json
import math
import os
import re
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
META = json.load(open("build/pages.json", encoding="utf-8"))
BASE = json.load(open("build/places-base.json", encoding="utf-8"))
MARK = "ECO:MANAGED"

KINDS = {
    "harm": ("Рана", "#b5543c"),
    "heal": ("Восстановление", "#4a7c59"),
    "keep": ("Охрана", "#2f6b8a"),
    "live": ("Жизнь с климатом", "#8f6318"),
}

# id, название, регион, широта, долгота, тип, текст, [файлы]
PLACES = [
    ("curonian", "Куршская коса", "Калининградская область", 55.17, 20.86, "heal",
     "Лес на косе свели к концу XVIII века, и песок пошёл: странствующие дюны засыпали около десятка селений. "
     "Двести лет ручной работы вернули сосны — но это сооружение, которое приходится держать до сих пор.",
     ["place-curonian.html"]),
    ("nikel", "Никель", "Мурманская область", 69.41, 30.22, "heal",
     "Плавильный цех, построенный в 1942 году, провёл последнюю плавку 23 декабря 2020-го. Выбросы серы "
     "у границы упали на порядок — а моногород остался без главной работы.",
     ["place-kola.html"]),
    ("monchegorsk", "Мончегорск", "Мурманская область", 67.94, 32.92, "harm",
     "Вокруг «Североникеля» — техногенная пустошь: десятилетия выбросов диоксида серы убили ельник, подлесок, "
     "местами и почву. Что восстанавливается и что нет — главный вопрос этого места.",
     ["place-kola.html", "essay-critical-minerals.html"]),
    ("kizhi", "Кижи", "Карелия", 62.07, 35.22, "keep",
     "Деревянные церкви XVII–XVIII веков, срубленные без единого гвоздя. Мастеров, способных повторить "
     "такие соединения, в России осталось меньше десяти.",
     ["essay-heritage-buildings.html", "essay-vernacular.html"]),
    ("korely", "Малые Корелы", "Архангельская область", 64.46, 40.95, "keep",
     "Деревянная архитектура Русского Севера исчезает от пожаров и заброшенности: дом без жителей "
     "приходит в упадок за десять-пятнадцать лет.",
     ["essay-heritage-buildings.html"]),
    ("moscow", "Москва, лето 2010-го", "Москва", 55.75, 37.62, "harm",
     "Дым лесных и торфяных пожаров накрыл город на несколько недель. С тех пор о воздухе говорят "
     "как о проблеме здоровья, а не только экологии.",
     ["essay-clean-air.html", "essay-heat-health.html"]),
    ("kamennaya", "Каменная степь", "Воронежская область", 51.05, 40.72, "heal",
     "Особая экспедиция Докучаева в 1890-х начала здесь сажать лесополосы и строить пруды, чтобы удержать "
     "в распаханной степи влагу и снег. Лесополосы растут до сих пор.",
     ["essay-living-soil.html"]),
    ("askania", "Аскания-Нова", "Херсонская область", 46.45, 33.87, "keep",
     "В 1898 году Фридрих Фальц-Фейн заповедал участок целинной степи — частным решением, на собственной "
     "земле, раньше первого государственного заповедника.",
     ["essay-zapovednik.html"]),
    ("chernobyl", "Чернобыльская зона", "Украина и Белоруссия", 51.39, 30.10, "heal",
     "После 1986 года из зоны вывезли людей, и около 4 200 км² остались без хозяйства, охоты и рубок. "
     "Получился крупнейший непреднамеренный заповедник Европы.",
     ["essay-aral-zone.html", "revision-nuclear.html"]),
    ("kalmykia", "Чёрные земли", "Калмыкия", 46.2, 45.3, "harm",
     "Деградация почв в калмыцкой степи — один из случаев соластальгии, для которой у живущих там "
     "редко находится название.",
     ["essay-eco-anxiety.html", "essay-living-soil.html"]),
    ("aral", "Аральское море", "Казахстан и Узбекистан", 45.0, 60.0, "harm",
     "Четвёртое по площади озеро мира отдали под хлопок — по плану, разумно и последовательно. На месте дна "
     "возник Аралкум, около 60 тысяч км² солончака; рыболовство Аральска и Муйнака исчезло.",
     ["essay-aral-zone.html", "essay-virtual-water.html"]),
    ("sochi", "Сочи", "Краснодарский край", 43.6, 39.73, "live",
     "Самый тёплый край шкалы: около 1 300 градусо-суток отопительного периода. Здесь дому важнее "
     "тень и проветривание, чем утепление.",
     ["essay-design-climate.html", "essay-passive-cooling.html"]),
    ("altai", "Алтай", "Республика Алтай", 50.3, 87.6, "keep",
     "Озёра и перевалы, которые каждый сезон принимают больше людей, чем рассчитаны их дороги и стоянки. "
     "Ехать не в пик — самое простое, что может сделать путешественник.",
     ["essay-leave-no-trace.html", "essay-slow-travel.html"]),
    ("norilsk", "Норильск", "Красноярский край", 69.35, 88.20, "harm",
     "Один из промышленных городов, где качество воздуха давно стало главной темой для жителей.",
     ["essay-clean-air.html", "essay-critical-minerals.html"]),
    ("krasnoyarsk", "Красноярск", "Красноярский край", 56.01, 92.87, "harm",
     "«Чёрное небо» — зимние дни при безветрии, когда выбросы повисают над городом.",
     ["essay-clean-air.html"]),
    ("olkhon", "Ольхон", "Байкал", 53.15, 107.35, "keep",
     "Самое популярное место Байкала: колеи в степи, стихийные свалки, нехватка очистных. "
     "Байкал в сентябре тише, дешевле и меньше страдает.",
     ["essay-leave-no-trace.html"]),
    ("barguzin", "Баргузинский заповедник", "Бурятия", 54.55, 109.75, "keep",
     "Первый заповедник страны, учреждён в конце 1916 года ради соболя, которого промысел почти уничтожил. "
     "Территория, изъятая не для людей, а от людей.",
     ["essay-zapovednik.html", "term-shifting-baseline.html"]),
    ("vitim", "Витим и Олёкма", "Забайкалье", 58.3, 116.5, "keep",
     "Здесь в 1860-х молодой Кропоткин искал борьбу за существование, а увидел взаимную помощь — "
     "и попутно исправил карту хребтов Восточной Азии.",
     ["essay-kropotkin.html"]),
    ("yakutsk", "Якутск", "Якутия", 62.03, 129.73, "live",
     "Около 10 000 градусо-суток — в восемь раз больше, чем в Сочи. Предельно компактный дом, "
     "проветриваемое подполье над мерзлотой, тройное остекление.",
     ["essay-design-climate.html", "essay-vernacular.html", "essay-passive-heating.html"]),
]


def proj(lon, lat):
    p0, p1 = [math.radians(x) for x in BASE["parallels"]]
    sy0 = math.sin(p0)
    n = (sy0 + math.sin(p1)) / 2
    c = 1 + sy0 * (2 * n - sy0)
    r0 = math.sqrt(c) / n

    def raw(lam, phi):
        r = math.sqrt(c - 2 * n * math.sin(phi)) / n
        return r * math.sin(lam * n), r0 - r * math.cos(lam * n)

    lam = math.radians(((lon + BASE["rotate"][0] + 180) % 360) - 180)
    x, y = raw(lam, math.radians(lat))
    _, yc = raw(0, math.radians(33.6442))  # центр по умолчанию у d3.geoConicEqualArea
    k = BASE["scale"]
    tx, ty = BASE["translate"]
    return tx + k * x, ty - k * (y - yc)


def title(f):
    t = META.get(f, {}).get("title", f)
    return re.sub(r" — Лаборатория №\d+$", "", t)


STYLE = """
<style>
.pl-hero{padding:9rem 4rem 1.5rem;max-width:1100px;margin:0 auto;}
.pl-tag{font-size:.72rem;letter-spacing:.2em;text-transform:uppercase;color:var(--moss);margin-bottom:1.4rem;}
.pl-hero h1{font-family:'Cormorant Garamond',serif;font-size:clamp(2.4rem,5vw,3.8rem);font-weight:300;line-height:1.05;margin-bottom:1.2rem;}
.pl-hero h1 em{font-style:italic;color:var(--moss);}
.pl-lead{font-size:.98rem;line-height:1.9;color:var(--ink-light);max-width:660px;}
.pl-map{max-width:1100px;margin:0 auto;padding:0 4rem;}
.pl-legend{display:flex;flex-wrap:wrap;gap:.5rem;margin:1.6rem 0 1rem;}
.pl-legend button{font:inherit;font-size:.74rem;letter-spacing:.06em;padding:.4rem .8rem;border:1px solid rgba(74,124,89,.3);background:var(--paper);color:var(--ink);cursor:pointer;display:flex;align-items:center;gap:.45rem;}
.pl-legend button i{width:10px;height:10px;border-radius:50%;display:inline-block;}
.pl-legend button[aria-pressed="true"]{background:var(--ink);color:var(--cream);border-color:var(--ink);}
.pl-wrap{position:relative;background:#eef2ec;border:1px solid rgba(74,124,89,.18);overflow:hidden;}
.pl-wrap svg{display:block;width:100%;height:auto;}
.pl-wrap .oth{fill:#f6f3ec;stroke:#c9cfc4;stroke-width:.6;}
.pl-wrap .ru{fill:#fbf9f4;stroke:#9fb0a0;stroke-width:.8;}
.pl-wrap .gr{fill:none;stroke:#c9d3c7;stroke-width:.5;stroke-dasharray:2 3;}
.pl-pt{cursor:pointer;}
.pl-pt circle{stroke:#fff;stroke-width:2;transition:r .15s;}
.pl-pt text{font-family:'Jost',sans-serif;font-size:11px;fill:var(--ink);paint-order:stroke;stroke:#fbf9f4;stroke-width:3px;}
.pl-pt:hover circle,.pl-pt:focus circle,.pl-pt.on circle{r:9;}
.pl-pt:focus{outline:none;}
.pl-pt.off{opacity:.15;pointer-events:none;}
.pl-pop{position:absolute;max-width:300px;background:var(--paper);border:1px solid rgba(74,124,89,.3);box-shadow:0 8px 24px rgba(28,43,30,.12);padding:1rem 1.1rem;font-size:.82rem;line-height:1.6;color:var(--ink-light);display:none;z-index:2;}
.pl-pop.show{display:block;}
.pl-pop h3{font-family:'Cormorant Garamond',serif;font-size:1.25rem;font-weight:400;color:var(--ink);line-height:1.2;margin-bottom:.15rem;}
.pl-pop .r{font-size:.62rem;letter-spacing:.14em;text-transform:uppercase;margin-bottom:.5rem;}
.pl-pop a{color:var(--moss);}
.pl-pop button{position:absolute;top:.4rem;right:.5rem;border:none;background:none;font-size:1.1rem;color:var(--ink-light);cursor:pointer;}
.pl-src{font-size:.68rem;color:var(--ink-light);margin-top:.5rem;}
.pl-list{max-width:1100px;margin:0 auto;padding:3rem 4rem 5rem;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1px;background:rgba(74,124,89,.12);}
.pl-card{background:var(--paper);padding:1.5rem 1.4rem;scroll-margin-top:6rem;}
.pl-card.hide{display:none;}
.pl-card:target,.pl-card.on{box-shadow:inset 3px 0 0 var(--moss);}
.pl-card .k{font-size:.6rem;letter-spacing:.16em;text-transform:uppercase;margin-bottom:.5rem;display:flex;gap:.4rem;align-items:center;}
.pl-card .k i{width:8px;height:8px;border-radius:50%;display:inline-block;}
.pl-card h2{font-family:'Cormorant Garamond',serif;font-size:1.45rem;font-weight:400;line-height:1.2;margin-bottom:.1rem;}
.pl-card .rg{font-size:.72rem;color:var(--ink-light);margin-bottom:.8rem;}
.pl-card p{font-size:.86rem;line-height:1.75;color:var(--ink-light);margin-bottom:.8rem;}
.pl-card ul{list-style:none;font-size:.82rem;line-height:1.6;}
.pl-card li::before{content:'→ ';color:var(--moss);}
@media(max-width:900px){.pl-list{grid-template-columns:1fr 1fr;}}
@media(max-width:720px){.pl-hero{padding:7rem 1.5rem 1rem;}.pl-map{padding:0;}.pl-legend{padding:0 1.5rem;}
  .pl-list{grid-template-columns:1fr;padding:2rem 1.5rem 4rem;}.pl-wrap{overflow-x:auto;}.pl-wrap svg{width:900px;max-width:none;}
  .pl-pop{position:fixed;left:1rem!important;right:1rem;bottom:1rem;top:auto!important;max-width:none;}}
</style>
"""

SCRIPT = """
<script>
(function(){var svg=document.getElementById('plSvg'),pop=document.getElementById('plPop'),wrap=svg&&svg.parentNode;if(!svg)return;
var D=window.PLACES||{};
function close(){pop.classList.remove('show');document.querySelectorAll('.pl-pt.on,.pl-card.on').forEach(function(e){e.classList.remove('on')})}
function open(id,el){var p=D[id];if(!p)return;close();el.classList.add('on');var c=document.getElementById('pl-'+id);if(c)c.classList.add('on');
pop.innerHTML='<button type="button" aria-label="Закрыть">×</button><div class="r" style="color:'+p.c+'">'+p.k+' · '+p.r+'</div><h3>'+p.n+'</h3><p>'+p.t+'</p><p><a href="#pl-'+id+'">Материалы о месте ↓</a></p>';
pop.querySelector('button').onclick=close;
var b=el.getBoundingClientRect(),w=wrap.getBoundingClientRect(),x=b.left-w.left+wrap.scrollLeft+14,y=b.top-w.top-10;
if(x+310>wrap.clientWidth+wrap.scrollLeft)x=b.left-w.left+wrap.scrollLeft-314;pop.style.left=Math.max(4,x)+'px';pop.style.top=Math.max(4,y)+'px';pop.classList.add('show')}
svg.querySelectorAll('.pl-pt').forEach(function(g){var id=g.getAttribute('data-id');
g.addEventListener('click',function(e){e.stopPropagation();open(id,g)});
g.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();open(id,g)}if(e.key==='Escape')close()})});
document.addEventListener('click',function(e){if(!pop.contains(e.target))close()});
document.querySelectorAll('.pl-legend button').forEach(function(b){b.addEventListener('click',function(){
var k=b.getAttribute('data-k');document.querySelectorAll('.pl-legend button').forEach(function(x){x.setAttribute('aria-pressed',x===b)});close();
document.querySelectorAll('.pl-pt').forEach(function(p){p.classList.toggle('off',k!=='all'&&p.getAttribute('data-k')!==k)});
document.querySelectorAll('.pl-card').forEach(function(p){p.classList.toggle('hide',k!=='all'&&p.getAttribute('data-k')!==k)})})});
})();
</script>
"""


def build():
    W, H = BASE["width"], BASE["height"]
    pts, cards, data = [], [], {}
    for pid, name, region, lat, lon, kind, text, files in PLACES:
        x, y = proj(lon, lat)
        kname, col = KINDS[kind]
        anchor, dx = ("end", -10) if x > W - 150 else ("start", 10)
        pts.append('<g class="pl-pt" data-id="%s" data-k="%s" tabindex="0" role="button" aria-label="%s, %s">'
                   '<circle cx="%.1f" cy="%.1f" r="6.5" fill="%s"/><text x="%.1f" y="%.1f" text-anchor="%s">%s</text></g>'
                   % (pid, kind, escape(name), escape(region), x, y, col, x + dx, y + 4, anchor, escape(name)))
        links = "".join('<li><a href="%s">%s</a></li>' % (f, escape(title(f))) for f in files if os.path.exists(f))
        cards.append('<article class="pl-card" id="pl-%s" data-k="%s"><div class="k" style="color:%s"><i style="background:%s"></i>%s</div>'
                     '<h2>%s</h2><div class="rg">%s</div><p>%s</p><ul>%s</ul></article>'
                     % (pid, kind, col, col, kname, escape(name), escape(region), escape(text), links))
        data[pid] = {"n": name, "r": region, "t": text, "k": kname, "c": col}
        for f in files:
            if not os.path.exists(f):
                print("  нет файла:", f)

    svg = ('<svg id="plSvg" viewBox="0 0 %d %d" role="group" aria-label="Карта: места России и соседних стран, о которых есть материалы">'
           '<path class="gr" d="%s"/><path class="oth" d="%s"/><path class="ru" d="%s"/>%s</svg>'
           % (W, H, BASE["graticule"], BASE["others"], BASE["russia"], "".join(pts)))
    legend = '<button type="button" data-k="all" aria-pressed="true">Все места</button>' + "".join(
        '<button type="button" data-k="%s" aria-pressed="false"><i style="background:%s"></i>%s</button>' % (k, c, n)
        for k, (n, c) in KINDS.items())

    body = ('\n<section class="pl-hero">\n  <div class="pl-tag">Места</div>\n  <h1>Карта <em>мест</em></h1>\n'
            '  <p class="pl-lead">Места, о которых на сайте рассказана история: где природу разрушили, где она '
            'возвращается, что охраняют и как живут с климатом от Сочи до Якутска. Нажмите на точку, чтобы '
            'прочитать коротко, или листайте список ниже.</p>\n</section>\n'
            '<section class="pl-map" aria-label="Карта">\n  <div class="pl-legend" role="group" aria-label="Тип места">%s</div>\n'
            '  <div class="pl-wrap">%s<div class="pl-pop" id="plPop" role="dialog" aria-live="polite"></div></div>\n'
            '  <p class="pl-src">Контуры — Natural Earth, общественное достояние; равновеликая коническая проекция. '
            'Точки поставлены приблизительно.</p>\n</section>\n'
            '<section class="pl-list" aria-label="Список мест">%s</section>\n'
            '<script>window.PLACES=%s;</script>\n'
            % (legend, svg, "".join(cards), json.dumps(data, ensure_ascii=False, separators=(",", ":"))))

    shell = open("about.html", encoding="utf-8").read()
    a = shell.find('<main id="content" tabindex="-1">') + len('<main id="content" tabindex="-1">')
    b = shell.find("</main>")
    pre, post = shell[:a], shell[b:]
    pre = re.sub(r"<!-- %s:head -->.*?<!-- /%s:head -->\n?" % (MARK, MARK), "", pre, flags=re.S)
    T = "Карта мест"
    D = ("Места России и соседних стран, о которых рассказано на «ЭкоСознании»: Куршская коса, Мончегорск "
         "и Никель, Арал и Чернобыльская зона, Каменная степь, Кижи, Байкал, Баргузинский заповедник, Якутск и другие.")
    pre = re.sub(r"<title>.*?</title>", "<title>%s — ЭкоСознание</title>" % T, pre, flags=re.S)
    for attr, val in [('name="description"', D), ('property="og:title"', T),
                      ('name="twitter:title"', T), ('property="og:description"', D),
                      ('name="twitter:description"', D)]:
        pre = re.sub(r'<meta %s content="[^"]*"' % attr, '<meta %s content="%s"' % (attr, val), pre)
    pre = pre.replace("</head>", STYLE + "</head>", 1)
    open("places.html", "w", encoding="utf-8").write(pre + body + SCRIPT + post)
    META["places.html"] = {"title": T, "title_full": T + " — ЭкоСознание", "description": D, "kind": "page"}
    json.dump(META, open("build/pages.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # страница пересобрана из оболочки без общего <head>: вернуть его (site.css, canonical, OG)
    import sys
    sys.path.insert(0, os.path.join(ROOT, "build"))
    import patch_pages
    patch_pages.patch("places.html")
    # строка «На карте мест» в конце материалов
    by_file = {}
    for pid, name, *_rest in PLACES:
        for fl in _rest[-1]:
            by_file.setdefault(fl, []).append((pid, name))
    for fl, lst in by_file.items():
        if not os.path.exists(fl):
            continue
        s = open(fl, encoding="utf-8").read()
        s = re.sub(r"<!-- %s:placelink -->.*?<!-- /%s:placelink -->\n" % (MARK, MARK), "", s, flags=re.S)
        block = ('<!-- %s:placelink -->\n<aside class="mapref" aria-label="На карте мест">'
                 '<span class="mapref-l">На карте мест</span>%s</aside>\n<!-- /%s:placelink -->\n'
                 % (MARK, "".join('<a href="places.html#pl-%s">%s</a>' % (p, escape(n)) for p, n in lst), MARK))
        j = s.rfind("</main>")
        open(fl, "w", encoding="utf-8").write(s[:j] + block + s[j:])
    print("places.html: %d мест, %.0f КБ; строка «На карте мест» в %d материалах"
          % (len(PLACES), os.path.getsize("places.html") / 1024, len(by_file)))


if __name__ == "__main__":
    build()
