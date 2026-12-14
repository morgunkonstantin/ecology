#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ЭкоСознание — калькуляторы (calc.html).

Три расчёта на одной странице:
  #carbon — углеродный след образа жизни (по разбивке из эссе «Полторы тонны»);
  #food   — углерод и вода в продуктовой корзине (Poore & Nemecek 2018,
            Water Footprint Network — те же числа, что в эссе о тарелке и воде);
  #solar  — выработка и окупаемость солнечных панелей на крыше
            (выработка по городам — из эссе «Солнечные панели на крыше»).

Все коэффициенты — в блоке DATA ниже; страница считает в браузере и ничего
никуда не отправляет. Кроме страницы скрипт ставит строку «Посчитать»
(блок ECO:MANAGED:calclink) в конец эссе, откуда взяты числа.

Запуск из корня сайта:   python3 build/make_calc.py
"""

import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
META = json.load(open("build/pages.json", encoding="utf-8"))
MARK = "ECO:MANAGED"

LINKS = {
    "essay-carbon-budget.html": [("calc.html#carbon", "Калькулятор углеродного следа")],
    "essay-diet-carbon.html": [("calc.html#food", "Углерод и вода в вашей корзине")],
    "essay-virtual-water.html": [("calc.html#food", "Углерод и вода в вашей корзине")],
    "essay-flight-carbon.html": [("calc.html#carbon", "Калькулятор углеродного следа")],
    "essay-rooftop-solar.html": [("calc.html#solar", "Окупятся ли панели на вашей крыше")],
    "essay-renewable-energy.html": [("calc.html#solar", "Окупятся ли панели на вашей крыше")],
}

STYLE = r"""
<style>
.cl-hero{padding:9rem 4rem 2rem;max-width:1000px;margin:0 auto;}
.cl-tag{font-size:.72rem;letter-spacing:.2em;text-transform:uppercase;color:var(--moss);margin-bottom:1.4rem;}
.cl-hero h1{font-family:'Cormorant Garamond',serif;font-size:clamp(2.4rem,5vw,3.8rem);font-weight:300;line-height:1.05;margin-bottom:1.4rem;}
.cl-hero h1 em{font-style:italic;color:var(--moss);}
.cl-lead{font-size:.98rem;line-height:1.9;color:var(--ink-light);max-width:640px;}
.cl-jump{display:flex;flex-wrap:wrap;gap:1px;background:rgba(74,124,89,.15);border:1px solid rgba(74,124,89,.15);margin-top:2.2rem;}
.cl-jump a{flex:1 1 220px;background:var(--paper);padding:1rem 1.2rem;text-decoration:none;color:inherit;}
.cl-jump a:hover{background:var(--warm);}
.cl-jump .j-l{font-size:.6rem;letter-spacing:.18em;text-transform:uppercase;color:var(--clay-text);margin-bottom:.35rem;}
.cl-jump .j-n{font-family:'Cormorant Garamond',serif;font-size:1.15rem;color:var(--ink);}
.cl-sec{max-width:1100px;margin:0 auto;padding:4.5rem 4rem;border-top:1px solid rgba(74,124,89,.2);}
.cl-sec h2{font-family:'Cormorant Garamond',serif;font-size:2.3rem;font-weight:300;line-height:1.1;margin-bottom:.6rem;}
.cl-sec h2 em{font-style:italic;color:var(--moss);}
.cl-intro{font-size:.9rem;line-height:1.85;color:var(--ink-light);max-width:640px;margin-bottom:2.2rem;}
.cl-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:3rem;align-items:start;}
.cl-form fieldset{border:none;margin:0 0 1.6rem;padding:0;}
.cl-form legend{font-size:.62rem;letter-spacing:.18em;text-transform:uppercase;color:var(--clay-text);margin-bottom:.7rem;}
.cl-row{display:grid;grid-template-columns:1fr 9.5rem;gap:.8rem;align-items:center;margin-bottom:.55rem;}
.cl-row label{font-size:.86rem;line-height:1.4;color:var(--ink);}
.cl-row label small{display:block;font-size:.72rem;color:var(--ink-light);}
.cl-form input,.cl-form select{width:100%;font:inherit;font-size:.88rem;padding:.45rem .6rem;border:1px solid rgba(74,124,89,.35);background:#fff;color:var(--ink);border-radius:0;}
.cl-form input:focus,.cl-form select:focus{outline:2px solid var(--moss);outline-offset:1px;}
.cl-form select{grid-column:1/-1;}
.cl-row.wide{grid-template-columns:1fr;}
.cl-out{position:sticky;top:6rem;background:var(--warm);padding:2rem;border:1px solid rgba(74,124,89,.15);}
.cl-big{font-family:'Cormorant Garamond',serif;font-size:3.2rem;font-weight:300;line-height:1;color:var(--ink);}
.cl-big small{font-size:1.1rem;color:var(--ink-light);}
.cl-sub{font-size:.78rem;color:var(--ink-light);margin:.4rem 0 1.4rem;}
.cl-bars{margin:1rem 0 1.4rem;}
.cl-bar{display:grid;grid-template-columns:7.5rem 1fr 3.6rem;gap:.6rem;align-items:center;font-size:.8rem;margin-bottom:.4rem;}
.cl-bar i{display:block;height:10px;background:var(--moss);min-width:2px;transition:width .25s;}
.cl-bar i.w{background:#5b8fa8;}
.cl-bar b{font-weight:400;text-align:right;color:var(--ink);font-variant-numeric:tabular-nums;}
.cl-scale{position:relative;height:46px;margin:1.6rem 0 2.4rem;border-bottom:1px solid rgba(74,124,89,.4);}
.cl-scale .t{position:absolute;bottom:-1px;width:1px;height:12px;background:var(--ink-light);}
.cl-scale .t.lo span{top:28px;}
.cl-scale .t span{position:absolute;top:14px;left:50%;transform:translateX(-50%);font-size:.66rem;white-space:nowrap;color:var(--ink-light);}
.cl-scale .me{position:absolute;bottom:-6px;width:12px;height:12px;border-radius:50%;background:var(--moss);transform:translateX(-50%);transition:left .25s;}
.cl-scale .me span{position:absolute;bottom:16px;left:50%;transform:translateX(-50%);font-size:.7rem;white-space:nowrap;color:var(--moss);font-weight:500;}
.cl-tips{margin-top:2.4rem;font-size:.84rem;line-height:1.7;color:var(--ink-light);}
.cl-tips b{display:block;font-size:.62rem;letter-spacing:.16em;text-transform:uppercase;font-weight:400;color:var(--clay-text);margin-bottom:.4rem;}
.cl-tips li{margin:0 0 .45rem 1rem;}
.cl-note{font-size:.74rem;line-height:1.7;color:var(--ink-light);margin-top:1.6rem;max-width:760px;}
.cl-months{display:grid;grid-template-columns:repeat(12,1fr);gap:3px;align-items:end;height:90px;margin:1rem 0 .3rem;}
.cl-months i{display:block;background:#d9a441;min-height:2px;transition:height .25s;}
.cl-mlab{display:grid;grid-template-columns:repeat(12,1fr);gap:3px;font-size:.6rem;color:var(--ink-light);text-align:center;}
.cl-kv{display:grid;grid-template-columns:1fr auto;gap:.35rem 1rem;font-size:.84rem;margin-top:1rem;}
.cl-kv span:nth-child(even){text-align:right;font-variant-numeric:tabular-nums;color:var(--ink);}
.cl-kv span:nth-child(odd){color:var(--ink-light);}
@media(max-width:860px){.cl-hero{padding:7rem 1.5rem 1.5rem;}.cl-sec{padding:3.5rem 1.5rem;}
  .cl-grid{grid-template-columns:1fr;gap:2rem;}.cl-out{position:static;}.cl-row{grid-template-columns:1fr 7.5rem;}}
</style>
"""

BODY = r"""
<section class="cl-hero">
  <div class="cl-tag">Посчитать</div>
  <h1>Кальку<em>ляторы</em></h1>
  <p class="cl-lead">Три расчёта на числах, которые уже разобраны в эссе сайта. Они показывают порядок величин и структуру: какие две-три статьи у вас самые большие и что сильнее всего на них влияет. Всё считается прямо в браузере, введённые данные никуда не отправляются.</p>
  <nav class="cl-jump" aria-label="Калькуляторы">
    <a href="#carbon"><div class="j-l">01 · Образ жизни</div><div class="j-n">Углеродный след за год</div></a>
    <a href="#food"><div class="j-l">02 · Кухня</div><div class="j-n">Углерод и вода в корзине</div></a>
    <a href="#solar"><div class="j-l">03 · Дом</div><div class="j-n">Солнечные панели на крыше</div></a>
  </nav>
</section>

<section class="cl-sec" id="carbon">
  <h2>Углеродный след <em>за год</em></h2>
  <p class="cl-intro">Статьи личного следа — те же, что в примере расчёта из эссе «<a href="essay-carbon-budget.html">Полторы тонны</a>». По умолчанию заполнен тот самый условный горожанин: квартира с центральным отоплением, метро, один отпуск у моря, обычная еда. Поменяйте то, что про вас иначе.</p>
  <div class="cl-grid">
    <form class="cl-form" id="fCarbon" onsubmit="return false">
      <fieldset><legend>Жильё</legend>
        <div class="cl-row"><label for="c_area">Площадь на одного человека, м²<small>квартира 50 м² на двоих — это 25</small></label><input id="c_area" type="number" min="5" max="300" step="1" value="25"></div>
        <div class="cl-row wide"><select id="c_heat" aria-label="Отопление">
          <option value="0.048" selected>Центральное отопление (газовая ТЭЦ)</option>
          <option value="0.045">Газовый котёл в своём доме</option>
          <option value="0.08">Электрическое отопление</option>
          <option value="0.027">Тепловой насос</option>
          <option value="0.10">Уголь</option>
          <option value="0.01">Дрова, пеллеты</option>
        </select></div>
        <div class="cl-row"><label for="c_el">Электричество на человека, кВт·ч в месяц<small>счёт за квартиру, делённый на число жильцов</small></label><input id="c_el" type="number" min="0" max="3000" step="5" value="85"></div>
      </fieldset>
      <fieldset><legend>Поездки</legend>
        <div class="cl-row"><label for="c_car">На машине, км в год</label><input id="c_car" type="number" min="0" max="100000" step="500" value="0"></div>
        <div class="cl-row wide"><select id="c_cartype" aria-label="Тип машины">
          <option value="0.22" selected>Бензиновая (8–9 л на 100 км)</option>
          <option value="0.20">Дизельная</option>
          <option value="0.13">Гибрид</option>
          <option value="0.07">Электромобиль</option>
        </select></div>
        <div class="cl-row"><label for="c_pass">Сколько человек обычно в машине</label><input id="c_pass" type="number" min="1" max="7" step="1" value="1"></div>
        <div class="cl-row"><label for="c_pt">Метро, автобус, электричка, км в неделю</label><input id="c_pt" type="number" min="0" max="2000" step="5" value="50"></div>
      </fieldset>
      <fieldset><legend>Перелёты в год, туда и обратно</legend>
        <div class="cl-row"><label for="c_f1">Короткие<small>до 1 500 км, например Москва — Сочи</small></label><input id="c_f1" type="number" min="0" max="50" step="1" value="1"></div>
        <div class="cl-row"><label for="c_f2">Средние<small>2–4 тыс. км, например Москва — Новосибирск</small></label><input id="c_f2" type="number" min="0" max="50" step="1" value="0"></div>
        <div class="cl-row"><label for="c_f3">Дальние<small>межконтинентальные</small></label><input id="c_f3" type="number" min="0" max="50" step="1" value="0"></div>
      </fieldset>
      <fieldset><legend>Еда</legend>
        <div class="cl-row wide"><select id="c_food" aria-label="Питание">
          <option value="2.5">Мясо почти каждый день, часто говядина</option>
          <option value="2.0" selected>Обычная смешанная еда</option>
          <option value="1.6">Мясо пару раз в неделю</option>
          <option value="1.5">Вегетарианская</option>
          <option value="1.1">Веганская</option>
        </select></div>
      </fieldset>
      <fieldset><legend>Вещи и услуги</legend>
        <div class="cl-row wide"><select id="c_stuff" aria-label="Вещи и услуги">
          <option value="1.2">Покупаю мало, чиню, беру подержанное</option>
          <option value="1.8" selected>Как большинство</option>
          <option value="2.6">Часто обновляю одежду и технику</option>
        </select></div>
      </fieldset>
    </form>
    <div class="cl-out" aria-live="polite">
      <div class="cl-big"><span id="cTotal">—</span> <small>т CO₂-экв. в год</small></div>
      <div class="cl-sub">порядок величин, а не точное число: разные калькуляторы расходятся в полтора-два раза</div>
      <div class="cl-bars" id="cBars"></div>
      <div class="cl-scale" id="cScale"></div>
      <div class="cl-tips" id="cTips"></div>
    </div>
  </div>
  <p class="cl-note">Как считается. Отопление — около 200 кВт·ч тепла на м² в год; для газовой ТЭЦ это ≈ 48 кг CO₂ на м², как в примере из эссе. Электричество — 0,4 кг на кВт·ч (энергосистема с большой долей газа и угля). Бензиновая машина — 0,22 кг на км (≈ 4 500 км на тонну), общественный транспорт — 0,04 кг на пассажиро-км. Короткий перелёт туда и обратно ≈ 0,4 т, средний ≈ 0,5 т, дальний ≈ 1,7 т — с учётом эффекта высоты. Еда и вещи — средние значения для разных образов жизни по данным IGES и Hot or Cool Institute («1.5-Degree Lifestyles») и Ivanova et al., 2020. Цели на человека — 2,5 т к 2030 году, 1,4 т к 2040-му и 0,7 т к 2050-му — из того же эссе. Сравнивайте результат с собой год назад, а не с другими: след сильно зависит от того, где человек живёт.</p>
</section>

<section class="cl-sec" id="food">
  <h2>Углерод и вода <em>в корзине</em></h2>
  <p class="cl-intro">Сколько чего вы покупаете на семью за обычную неделю? Расчёт берёт килограммы CO₂ на килограмм продукта из эссе «<a href="essay-diet-carbon.html">Углеродный след тарелки</a>» и литры воды — из «<a href="essay-virtual-water.html">Виртуальной воды</a>». Видно сразу, что оба следа тянет одна и та же строка.</p>
  <div class="cl-grid">
    <form class="cl-form" id="fFood" onsubmit="return false">
      <fieldset><legend>Килограммов в неделю</legend><div id="foodRows"></div></fieldset>
      <div class="cl-row"><label for="f_people">Сколько человек в семье</label><input id="f_people" type="number" min="1" max="12" step="1" value="2"></div>
    </form>
    <div class="cl-out" aria-live="polite">
      <div class="cl-big"><span id="fCO2">—</span> <small>т CO₂-экв. в год на человека</small></div>
      <div class="cl-sub" id="fWaterLine">—</div>
      <div class="cl-bars" id="fBars"></div>
      <div class="cl-tips" id="fTips"></div>
    </div>
  </div>
  <p class="cl-note">Как считается. Углерод — Poore &amp; Nemecek, Science, 2018 (вся цепочка от поля до магазина); для молока — 3,2 кг на литр по тому же исследованию. Вода — Water Footprint Network (дождевая и поливная вода, включая воду на корма); для баранины 10 400 л/кг, для бобовых 4 000 л/кг по той же базе; рыбу с фермы база не оценивает, поэтому её водный след здесь не учтён. Корзина покрывает не всю еду: масла, сахар, напитки, готовые блюда и еда вне дома сюда не попадают.</p>
</section>

<section class="cl-sec" id="solar">
  <h2>Солнечные панели <em>на крыше</em></h2>
  <p class="cl-intro">Сколько даст сетевая солнечная станция в вашем городе и когда она окупится. Выработка по городам — из эссе «<a href="essay-rooftop-solar.html">Солнечные панели на крыше</a>». Цены и тарифы меняются быстрее эссе, поэтому их нужно вписать свои: возьмите расчёт у двух-трёх монтажников и тариф из квитанции.</p>
  <div class="cl-grid">
    <form class="cl-form" id="fSolar" onsubmit="return false">
      <fieldset><legend>Где и сколько</legend>
        <div class="cl-row wide"><select id="s_city" aria-label="Город">
          <option value="3.8">Чита — 3,8 кВт·ч в сутки на 1 кВт</option>
          <option value="3.7">Астрахань — 3,7</option>
          <option value="3.5">Краснодар, Сочи — 3,5</option>
          <option value="3.4">Владивосток — 3,4</option>
          <option value="3.3">Иркутск — 3,3</option>
          <option value="3.0">Новосибирск — 3,0</option>
          <option value="2.6" selected>Москва — 2,6</option>
          <option value="2.4">Санкт-Петербург — 2,4</option>
        </select></div>
        <div class="cl-row"><label for="s_kw">Мощность панелей, кВт<small>1 кВт — около 5 м² крыши</small></label><input id="s_kw" type="number" min="0.5" max="15" step="0.5" value="5"></div>
        <div class="cl-row"><label for="s_use">Дом потребляет, кВт·ч в месяц</label><input id="s_use" type="number" min="50" max="5000" step="10" value="400"></div>
        <div class="cl-row"><label for="s_self">Доля выработки, которую вы тратите сразу, %<small>без аккумулятора обычно 30–40%</small></label><input id="s_self" type="number" min="10" max="100" step="5" value="35"></div>
      </fieldset>
      <fieldset><legend>Деньги — впишите свои</legend>
        <div class="cl-row"><label for="s_price">Цена станции под ключ, ₽ за 1 кВт</label><input id="s_price" type="number" min="10000" max="500000" step="5000" value="70000"></div>
        <div class="cl-row"><label for="s_tariff">Ваш тариф, ₽ за кВт·ч</label><input id="s_tariff" type="number" min="0.5" max="60" step="0.1" value="6.5"></div>
        <div class="cl-row"><label for="s_sell">Цена продажи излишков в сеть, ₽ за кВт·ч<small>не выше средней оптовой</small></label><input id="s_sell" type="number" min="0" max="20" step="0.1" value="2"></div>
      </fieldset>
    </form>
    <div class="cl-out" aria-live="polite">
      <div class="cl-big"><span id="sYield">—</span> <small>кВт·ч в год</small></div>
      <div class="cl-sub" id="sShare">—</div>
      <div class="cl-months" id="sMonths" aria-hidden="true"></div>
      <div class="cl-mlab" aria-hidden="true"><span>я</span><span>ф</span><span>м</span><span>а</span><span>м</span><span>и</span><span>и</span><span>а</span><span>с</span><span>о</span><span>н</span><span>д</span></div>
      <div class="cl-kv" id="sKV"></div>
      <div class="cl-tips" id="sTips"></div>
    </div>
  </div>
  <p class="cl-note">Как считается. Годовая выработка — суточная выработка 1 кВт в выбранном городе × мощность × 365 (оценка редакции по PVGIS и NASA POWER для панелей на юг с оптимальным наклоном; реальные значения отличаются на 10–15%). По месяцам выработка распределена по профилю Москвы из того же эссе. Панели теряют около 0,5% мощности в год; инвертор меняют раз в 10–15 лет — здесь его замена заложена на 12-й год как 15% цены станции. Окупаемость — простая, без инфляции и роста тарифов. Выбросы — по 0,4 кг CO₂ на кВт·ч сетевого электричества.</p>
</section>
"""

SCRIPT = r"""
<script>
(function(){
var $=function(id){return document.getElementById(id)};
function num(id){var v=parseFloat(String($(id).value).replace(',','.'));return isFinite(v)?v:0}
function fmt(x,d){return x.toLocaleString('ru-RU',{minimumFractionDigits:d||0,maximumFractionDigits:d||0})}
function bars(el,rows,max,cls,unit,d){el.innerHTML=rows.map(function(r){return '<div class="cl-bar"><span>'+r[0]+'</span><i class="'+(cls||'')+'" style="width:'+(max?Math.max(1,100*r[1]/max):0)+'%"></i><b>'+fmt(r[1],d)+(unit||'')+'</b></div>'}).join('')}

/* 1. Углеродный след */
function carbon(){
  var heat=num('c_area')*parseFloat($('c_heat').value);
  var el=num('c_el')*12*0.4/1000;
  var car=num('c_car')*parseFloat($('c_cartype').value)/Math.max(1,num('c_pass'))/1000;
  var pt=num('c_pt')*52*0.04/1000;
  var fl=num('c_f1')*0.4+num('c_f2')*0.5+num('c_f3')*1.7;
  var food=parseFloat($('c_food').value), stuff=parseFloat($('c_stuff').value);
  var rows=[['Отопление',heat],['Электричество',el],['Машина',car],['Транспорт',pt],['Перелёты',fl],['Еда',food],['Вещи, услуги',stuff]];
  var tot=rows.reduce(function(a,r){return a+r[1]},0);
  $('cTotal').textContent=fmt(tot,1);
  bars($('cBars'),rows,Math.max.apply(null,rows.map(function(r){return r[1]})),'',' т',1);
  var M=Math.max(8,Math.ceil(tot+1)),pos=function(v){return (100*Math.min(v,M)/M)+'%'};
  $('cScale').innerHTML=[[0.7,'цель 2050',''],[1.4,'2040',' lo'],[2.5,'2030','']].map(function(t){return '<div class="t'+t[2]+'" style="left:'+pos(t[0])+'"><span>'+t[1]+'</span></div>'}).join('')+'<div class="me" style="left:'+pos(tot)+'"><span>вы · '+fmt(tot,1)+' т</span></div>';
  var tips=[],srt=rows.slice().sort(function(a,b){return b[1]-a[1]});
  var adv={'Отопление':'утепление дома и окон, регулировка батарей, тепловой насос вместо котла — <a href="essay-passive-heating.html">пассивное отопление</a>, <a href="essay-carbon-budget.html#heat">тепло, которое уходит в форточку</a>',
    'Электричество':'экономичная техника и свет, отказ от лишнего — а в своём доме <a href="calc.html#solar">панели на крыше</a>',
    'Машина':'часть поездок — на общественном транспорте или велосипеде, попутчики; жизнь без своей машины в среднем снимает ≈ 2 т',
    'Транспорт':'это уже одна из самых чистых статей — её трогать не нужно',
    'Перелёты':'один дальний перелёт меньше — ≈ 1,7 т; поезд вместо самолёта, реже и дольше — <a href="essay-flight-carbon.html">самолёт в комнате</a>',
    'Еда':'меньше говядины, баранины и сыра; бобовые вместо мяса пару раз в неделю — <a href="#food">посчитать корзину</a>, <a href="essay-diet-carbon.html">след тарелки</a>',
    'Вещи, услуги':'реже покупать новое, чинить, брать подержанное — <a href="essay-right-to-repair.html">право на ремонт</a>'};
  srt.slice(0,3).forEach(function(r){if(r[1]>0.15)tips.push('<li><strong>'+r[0]+'</strong> ('+fmt(r[1],1)+' т): '+adv[r[0]]+'</li>')});
  $('cTips').innerHTML='<b>Ваши три самые большие статьи</b><ul>'+tips.join('')+'</ul><p>И третий шаг из эссе: сделать что-то за пределами квартиры — утепление на собрании собственников, велодорожки, энергосбережение на работе. Он обычно даёт больше первых двух вместе.</p>';
}

/* 2. Корзина: углерод и вода */
var FOOD=[['Говядина',60,15400,0.3],['Баранина',24,10400,0],['Свинина',7,6000,0.4],['Курица',6,4300,0.8],['Рыба с фермы',5,null,0.3],['Сыр',21,5000,0.3],['Молоко, л',3.2,1000,3],['Яйца',4.5,3300,0.5],['Рис',4,2500,0.5],['Хлеб',1.4,1600,1.5],['Бобовые',2,4000,0.2],['Овощи',0.5,300,4],['Орехи',0.4,9000,0.1]];
$('foodRows').innerHTML=FOOD.map(function(f,i){return '<div class="cl-row"><label for="fd'+i+'">'+f[0]+'<small>'+fmt(f[1],1)+' кг CO₂'+(f[2]?' · '+fmt(f[2])+' л воды':'')+' на кг</small></label><input id="fd'+i+'" type="number" min="0" max="50" step="0.1" value="'+f[3]+'"></div>'}).join('');
function food(){
  var ppl=Math.max(1,num('f_people')),rows=[],co=0,wa=0;
  FOOD.forEach(function(f,i){var kg=num('fd'+i)*52/ppl;var c=kg*f[1]/1000,w=f[2]?kg*f[2]/1000:0;co+=c;wa+=w;rows.push([f[0],c,w])});
  $('fCO2').textContent=fmt(co,2);
  $('fWaterLine').innerHTML='и ≈ <strong>'+fmt(wa)+' м³</strong> воды в год на человека — это '+fmt(wa*1000/365)+' литров в день';
  var srt=rows.filter(function(r){return r[1]>0||r[2]>0}).sort(function(a,b){return b[1]-a[1]});
  var mc=Math.max.apply(null,srt.map(function(r){return r[1]}).concat([0.001])),mw=Math.max.apply(null,srt.map(function(r){return r[2]}).concat([0.001]));
  $('fBars').innerHTML='<div class="cl-bar"><span></span><span style="font-size:.66rem;color:var(--ink-light)">углерод, т · <span style="color:#436a7c">вода, м³</span></span><span></span></div>'+srt.map(function(r){return '<div class="cl-bar"><span>'+r[0]+'</span><span><i style="width:'+Math.max(1,100*r[1]/mc)+'%"></i><i class="w" style="width:'+(r[2]?Math.max(1,100*r[2]/mw):0)+'%;margin-top:3px"></i></span><b>'+fmt(r[1],2)+'<br><span style="color:#436a7c">'+(r[2]?fmt(r[2]):'—')+'</span></b></div>'}).join('');
  var beef=num('fd0')*52/ppl, t=[];
  if(beef>0){var save=beef/2*(60-2)/1000,ws=beef/2*(15400-4000)/1000;t.push('<li>Если половину говядины заменить бобовыми, след станет меньше на <strong>'+fmt(save,2)+' т CO₂</strong> и <strong>'+fmt(ws)+' м³</strong> воды в год на человека.</li>')}
  var cheese=num('fd5')*52/ppl;if(cheese>3)t.push('<li>Сыр — неожиданно тяжёлая строка: 21 кг CO₂ на килограмм, втрое больше курицы.</li>');
  t.push('<li>«Местное» мало что меняет: транспорт — малая доля следа еды. Важнее, <em>что</em> лежит в корзине, чем <em>откуда</em> оно приехало.</li>');
  $('fTips').innerHTML='<b>Что это значит</b><ul>'+t.join('')+'</ul>';
}

/* 3. Солнечные панели */
var MOS=[20,45,85,115,140,140,140,115,80,45,18,12];
function solar(){
  var d=parseFloat($('s_city').value),kw=num('s_kw'),yr=d*365*kw,k=yr/(950*kw||1);
  var mon=MOS.map(function(m){return m*kw*k}),mx=Math.max.apply(null,mon);
  $('sMonths').innerHTML=mon.map(function(m){return '<i style="height:'+(100*m/mx)+'%" title="'+fmt(m)+' кВт·ч"></i>'}).join('');
  $('sYield').textContent=fmt(yr);
  var use=num('s_use')*12,self=Math.min(yr*num('s_self')/100,use),exp=yr-self;
  $('sShare').textContent='Это '+fmt(100*yr/Math.max(use,1))+'% годового потребления дома; июнь даёт в 10–12 раз больше декабря.';
  var cost=num('s_price')*kw,tar=num('s_tariff'),sell=num('s_sell');
  var save1=self*tar+exp*sell, cum=-cost, pay=null, sum25=0;
  for(var y=1;y<=30;y++){var deg=Math.pow(0.995,y-1);var s=save1*deg;cum+=s;if(y===12)cum-=0.15*cost;if(y<=25)sum25+=s;if(pay===null&&cum>=0)pay=y}
  var co2=yr*0.4/1000;
  $('sKV').innerHTML=['Станция стоит',fmt(cost)+' ₽','Тратите сразу',fmt(self)+' кВт·ч','Отдаёте в сеть',fmt(exp)+' кВт·ч','Экономия в первый год',fmt(save1)+' ₽','Окупаемость',pay?('≈ '+pay+' '+(pay%10===1&&pay%100!==11?'год':(pay%10>=2&&pay%10<=4&&(pay%100<10||pay%100>=20)?'года':'лет'))):'больше 30 лет','Меньше выбросов',fmt(co2,1)+' т CO₂ в год'].map(function(x){return '<span>'+x+'</span>'}).join('');
  var t=[];
  if(!pay||pay>15)t.push('<li>При дешёвом сетевом тарифе станция окупается долго. Быстрее всего — там, где электричество дорогое или его нет: дача без сети, частые отключения, дизель-генератор.</li>');
  if(num('s_self')<50)t.push('<li>Каждый процент, потраченный сразу, стоит в '+fmt(tar/Math.max(sell,0.1),0)+' раз дороже проданного: таймеры на стирку, посуду и бойлер днём, тепловой насос, электромобиль поднимают долю.</li>');
  t.push('<li>Зимой в средней полосе выработка почти исчезает — без сети или аккумулятора и генератора дом на одних панелях не проживёт.</li>');
  $('sTips').innerHTML='<b>На что смотреть</b><ul>'+t.join('')+'</ul>';
}

function bind(form,fn){$(form).addEventListener('input',fn);$(form).addEventListener('change',fn);fn()}
bind('fCarbon',carbon);bind('fFood',food);bind('fSolar',solar);
})();
</script>
"""


def build():
    shell = open("about.html", encoding="utf-8").read()
    a = shell.find('<main id="content" tabindex="-1">') + len('<main id="content" tabindex="-1">')
    b = shell.find("</main>")
    pre, post = shell[:a], shell[b:]
    pre = re.sub(r"<!-- %s:head -->.*?<!-- /%s:head -->\n?" % (MARK, MARK), "", pre, flags=re.S)
    T = "Калькуляторы"
    D = ("Три расчёта на числах из эссе «ЭкоСознания»: углеродный след образа жизни, "
         "углерод и вода в продуктовой корзине, выработка и окупаемость солнечных панелей "
         "на крыше в городах России.")
    pre = re.sub(r"<title>.*?</title>", "<title>%s — ЭкоСознание</title>" % T, pre, flags=re.S)
    for attr, val in [('name="description"', D), ('property="og:title"', T),
                      ('name="twitter:title"', T), ('property="og:description"', D),
                      ('name="twitter:description"', D)]:
        pre = re.sub(r'<meta %s content="[^"]*"' % attr, '<meta %s content="%s"' % (attr, val), pre)
    pre = pre.replace("</head>", STYLE + "</head>", 1)
    open("calc.html", "w", encoding="utf-8").write(pre + BODY + SCRIPT + post)
    META["calc.html"] = {"title": T, "title_full": T + " — ЭкоСознание", "description": D, "kind": "page"}
    json.dump(META, open("build/pages.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # страница пересобрана из оболочки без общего <head>: вернуть его (site.css, canonical, OG)
    import sys
    sys.path.insert(0, os.path.join(ROOT, "build"))
    import patch_pages
    patch_pages.patch("calc.html")

    n = 0
    for f, links in LINKS.items():
        s = open(f, encoding="utf-8").read()
        s = re.sub(r"<!-- %s:calclink -->.*?<!-- /%s:calclink -->\n" % (MARK, MARK), "", s, flags=re.S)
        block = ('<!-- %s:calclink -->\n<aside class="mapref" aria-label="Посчитать">'
                 '<span class="mapref-l">Посчитать</span>%s</aside>\n<!-- /%s:calclink -->\n'
                 % (MARK, "".join('<a href="%s">%s →</a>' % l for l in links), MARK))
        j = s.rfind("</main>")
        s = s[:j] + block + s[j:]
        open(f, "w", encoding="utf-8").write(s)
        n += 1
    print("calc.html: %.0f КБ; строка «Посчитать» в %d эссе" % (os.path.getsize("calc.html") / 1024, n))


if __name__ == "__main__":
    build()
