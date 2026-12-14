/* ЭкоСознание — подложка «Карты мест» (build/places-base.json).
   Запускается редко, только если нужно поменять охват или проекцию:
     cd build/geo && npm i world-atlas@2.0.2 topojson-client@3.1.0 d3-geo@3.1.1 && node make_places_base.js
   Данные — Natural Earth 1:50m для России и 1:110m для соседей (общественное достояние) через пакет world-atlas.
   Проекция — равновеликая коническая, параметры записываются в JSON,
   чтобы build/make_places.py пересчитывал точки той же формулой. */
const fs = require('fs'), path = require('path');
const topo = require('topojson-client');
const d3 = require('d3-geo');
const world = require('world-atlas/countries-50m.json');
const world110 = require('world-atlas/countries-110m.json');
const W = 1000, H = 620;
const P = { rotate: [-80, 0], parallels: [50, 68] };
const countries = topo.feature(world, world.objects.countries).features;
const ru = countries.find(f => f.properties.name === 'Russia');
// охват: от Калининграда и Арала до Чукотки
const bbox = { type: 'MultiPoint', coordinates: [[19, 54], [60, 40], [100, 48], [150, 50], [180, 66], [100, 78], [32, 70]] };
const proj = d3.geoConicEqualArea().rotate(P.rotate).parallels(P.parallels).fitExtent([[16, 16], [W - 16, H - 16]], bbox);
const clip = { type: 'Polygon', coordinates: [[[10, 35], [10, 82], [190, 82], [190, 35], [10, 35]]] };
proj.clipExtent([[0, 0], [W, H]]);
const pathGen = d3.geoPath(proj).digits(0);
const c110 = topo.feature(world110, world110.objects.countries).features;
const others = { type: 'FeatureCollection', features: c110.filter(f => f.properties.name !== 'Russia') };
const grat = d3.geoGraticule().extent([[20, 40], [190, 80]]).step([20, 10])();
const out = {
  width: W, height: H, rotate: P.rotate, parallels: P.parallels,
  scale: proj.scale(), translate: proj.translate(),
  others: pathGen(others), russia: pathGen(ru), graticule: pathGen(grat),
  test: { lon: 37.62, lat: 55.75, xy: proj([37.62, 55.75]) },
  source: 'Natural Earth 1:50m (Russia), 1:110m (others) via world-atlas@2.0.2'
};
fs.writeFileSync(path.join(__dirname, '..', 'places-base.json'), JSON.stringify(out));
console.log('places-base.json', Math.round(JSON.stringify(out).length / 1024), 'KB', out.test.xy);
