// A capture of the real take-review page (scripts/review_server.py) for the S shots that show it (S27a, S27d). Read-only: every request that isn't a GET to the review server or to the page's
// own web fonts (Google Fonts) is aborted, and nothing on the page is clicked or focused, so takes.json can't change.
// The page is shown as it is, never re-created.
//
//   node scripts/review_capture.mjs http://127.0.0.1:8779/ assets/gen/review/<YYYYmmdd-HHMMSS> verse1 verse1_chorus song_take
//
// Writes <out>/<section>.png (each section's own screenshot, the page at 1280 px wide) and <out>/capture.json (the
// page URL, time, blocked requests, and for each section its size and every take card's id, box and note as shown).
import fs from 'node:fs';
import path from 'node:path';
import puppeteer from 'puppeteer';

const [url, outDir, ...sections] = process.argv.slice(2);
if (!url || !outDir || !sections.length) throw new Error('usage: review_capture.mjs <url> <out dir> <section> ...');
fs.mkdirSync(outDir, {recursive: true});
const origin = new URL(url).origin;
const browser = await puppeteer.launch({args: ['--no-sandbox', '--disable-gpu', '--disable-gpu-rasterization']});
const page = await browser.newPage();
await page.setViewport({width: 1280, height: 1000, deviceScaleFactor: 1});
await page.setRequestInterception(true);
const blocked = [];
page.on('request', (r) => {
  const u = r.url();
  const fonts = u.startsWith('https://fonts.googleapis.com/') || u.startsWith('https://fonts.gstatic.com/');
  if (r.method() === 'GET' && (u.startsWith(origin) || u.startsWith('data:') || fonts)) r.continue();
  else { blocked.push(`${r.method()} ${r.url()}`); r.abort(); }
});
await page.goto(url, {waitUntil: 'networkidle0', timeout: 600000});
await page.waitForSelector('section.sec', {timeout: 60000});
// Waveforms are drawn from the previews as they arrive; wait for the network to stay quiet.
await page.waitForNetworkIdle({idleTime: 3000, timeout: 600000});
const info = {url, captured_at: new Date().toISOString(), viewport_width: 1280, sections: {}};
for (const sec of sections) {
  const box = await page.$eval(`section.sec[data-sec="${sec}"]`, (el) => {
    const r = el.getBoundingClientRect();
    const takes = [...el.querySelectorAll('.take')].map((t) => {
      const b = t.getBoundingClientRect(), n = t.querySelector('[data-f=note]');
      return {id: t.dataset.take, x: b.x - r.x, y: b.y - r.y, w: b.width, h: b.height, note: n ? n.value : null,
        rejected: t.classList.contains('rejected'), chosen: t.classList.contains('chosen')};
    });
    // YuE2's score stage: each score card's box, and whether the user approved or rejected it (S27d)
    const scores = [...el.querySelectorAll('.scorecard')].map((c) => {
      const b = c.getBoundingClientRect();
      return {x: b.x - r.x, y: b.y - r.y, w: b.width, h: b.height, approved: c.classList.contains('approved'),
        rejected: c.classList.contains('rejected'), text: (c.querySelector('.score') || c).textContent.trim().slice(0, 80)};
    });
    return {x: r.x + window.scrollX, y: r.y + window.scrollY, w: r.width, h: r.height, takes, scores};
  });
  // Viewport sized to the section, scrolled to it (no tiling, GPU raster off); the clip is in page coordinates.
  await page.setViewport({width: 1280, height: Math.ceil(box.h), deviceScaleFactor: 1});
  await page.evaluate((y) => window.scrollTo(0, y), box.y);
  await new Promise((r) => setTimeout(r, 400));
  const top = await page.$eval(`section.sec[data-sec="${sec}"]`, (el) => el.getBoundingClientRect().y + window.scrollY);
  await page.screenshot({path: path.join(outDir, `${sec}.png`), clip: {x: box.x, y: top, width: box.w, height: box.h}});
  info.sections[sec] = {...box, png: `${sec}.png`};
  await page.setViewport({width: 1280, height: 1000, deviceScaleFactor: 1});
  console.log(`${sec}: ${Math.round(box.w)} x ${Math.round(box.h)} px, ${box.takes.length} takes`);
}
info.blocked_requests = blocked;
fs.writeFileSync(path.join(outDir, 'capture.json'), JSON.stringify(info, null, 1));
console.log(`blocked ${blocked.length} non-GET or off-site requests; ${path.join(outDir, 'capture.json')}`);
await browser.close();
