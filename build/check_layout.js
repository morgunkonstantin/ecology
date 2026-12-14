// Проверка вёрстки в браузере: на всех страницах сайта при ширине 390 и 1440 px
//   — нет горизонтальной прокрутки;
//   — нет ошибок JavaScript и не найденных ресурсов (404).
// Запуск: из корня сайта поднять сервер  python3 -m http.server 8766
//          и выполнить                    node build/check_layout.js [порт]
// В GitHub Actions запускается из .github/workflows/check.yml.
const { chromium } = require('playwright');
const fs = require('fs');
const PORT = process.argv[2] || '8766';
const BASE = 'http://localhost:' + PORT + '/';
const pages = fs.readdirSync('.').filter(f => f.endsWith('.html')).sort();

(async () => {
  const browser = await chromium.launch();
  const problems = [];
  for (const width of [390, 1440]) {
    const ctx = await browser.newContext({ viewport: { width, height: 900 } });
    // внешние шрифты и картинки не нужны для проверки и могут быть недоступны
    await ctx.route(url => !url.href.startsWith(BASE), r => r.abort());
    const page = await ctx.newPage();
    let current = '';
    page.on('pageerror', e => problems.push(`${width}px ${current}: ошибка JS — ${e.message.split('\n')[0]}`));
    page.on('response', r => {
      if (r.status() >= 400 && r.url().startsWith(BASE)) problems.push(`${width}px ${current}: ${r.status()} ${r.url().slice(BASE.length)}`);
    });
    for (const f of pages) {
      current = f;
      try {
        await page.goto(BASE + f, { waitUntil: 'load', timeout: 30000 });
        await page.waitForTimeout(150);
        const r = await page.evaluate(() => {
          const sw = document.documentElement.scrollWidth, w = innerWidth;
          if (sw <= w + 1) return null;
          // элемент, который выступает дальше всех (кроме содержимого фиксированных панелей)
          let who = '', far = w + 2;
          const inFixed = e => { for (; e && e !== document.body; e = e.parentElement) if (getComputedStyle(e).position === 'fixed') return true; return false; };
          for (const e of document.querySelectorAll('body *')) {
            const b = e.getBoundingClientRect();
            if (b.width > 0 && b.right > far && !inFixed(e)) {
              far = b.right;
              who = e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className ? '.' + e.className.split(' ')[0] : '');
            }
          }
          return `горизонтальная прокрутка: ширина ${sw} при окне ${w}` + (who ? ` (дальше всех выступает ${who})` : '');
        });
        if (r) problems.push(`${width}px ${f}: ${r}`);
      } catch (e) {
        problems.push(`${width}px ${f}: не открылась — ${e.message.split('\n')[0]}`);
      }
    }
    await ctx.close();
  }
  await browser.close();
  for (const p of problems) console.log('ОШИБКА:', p);
  console.log(`Проверено страниц: ${pages.length} × 2 ширины · ошибок: ${problems.length}`);
  process.exit(problems.length ? 1 : 0);
})();
