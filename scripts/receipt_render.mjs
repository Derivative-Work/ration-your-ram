// S29: the real Micro Center receipt, redacted, as an image for Remotion (brief: "Redact the name, serial numbers, card
// digits, reference number, barcode, staff names and the game voucher code"; the date and the 5090, RAM and SSD lines
// stay legible).
//
//   node scripts/receipt_render.mjs private/micro_center_receipt.html video/public/gen/receipt_redacted.png
//
// The receipt itself stays in private/ (gitignored). Redaction happens in the page before anything is drawn: each
// sensitive value is replaced by block characters on black, so the image never contains it. Values are found by their
// labels and shapes, never by the values themselves, so this file holds no personal data. Every network request is
// blocked (remote product photos, tracking, the inline barcode), and images are hidden. Writes the image and, beside
// it, <name>.json with the count of each kind of redaction and the crop.
import fs from 'node:fs';
import puppeteer from 'puppeteer';

const [src, out, dataOut] = process.argv.slice(2);
const CFG = JSON.parse(fs.readFileSync(new URL('../config/receipt.json', import.meta.url)));
if (!src || !out) throw new Error('usage: receipt_render.mjs <receipt.html> <out.png>');
if (fs.existsSync(out)) throw new Error(`${out} exists; never overwritten`);

// GPU raster in this VM repeated tiles of tall pages (production log 71), so render on the CPU.
const browser = await puppeteer.launch({args: ['--no-sandbox', '--disable-gpu', '--disable-gpu-rasterization']});
const page = await browser.newPage();
await page.setRequestInterception(true);
let blocked = 0;
page.on('request', (r) => { if (r.url().startsWith('data:') || r.url().startsWith('about:')) r.continue(); else { blocked++; r.abort(); } });
await page.setViewport({width: 760, height: 1200, deviceScaleFactor: 2});
await page.setContent(fs.readFileSync(src, 'utf8'), {waitUntil: 'domcontentloaded'});

const report = await page.evaluate((CFG) => {
  const counts = {};
  const BLOCK = (s) => '\u2588'.repeat(Math.max(4, Math.min(28, s.length)));
  const mark = (node, re, kind) => {
    const t = node.nodeValue;
    if (!re.test(t)) return false;
    re.lastIndex = 0;
    const frag = document.createDocumentFragment();
    let last = 0, m;
    while ((m = re.exec(t))) {
      const [all, keep = '', secret] = m;
      frag.append(t.slice(last, m.index) + keep);
      const s = document.createElement('span');
      s.textContent = BLOCK(secret ?? all.slice(keep.length));
      s.style.cssText = 'background:#000;color:#000;';
      frag.append(s);
      counts[kind] = (counts[kind] || 0) + 1;
      last = m.index + all.length;
      if (!re.global) break;
    }
    frag.append(t.slice(last));
    node.replaceWith(frag);
    return true;
  };
  // Label-value pairs may sit in separate nodes: redact the node that follows a label.
  const labelled = [['Customer', 'name'], ['CSR', 'staff name'], ['Reference Number', 'reference number'],
                    ['General Manager', 'staff name']];
  const texts = () => { const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); const a = []; while (w.nextNode()) a.push(w.currentNode); return a; };
  for (const [label, kind] of labelled) {
    const all = texts();
    for (let i = 0; i < all.length; i++) {
      const v = all[i].nodeValue;
      const at = v.indexOf(label);
      if (at < 0) continue;
      const rest = v.slice(at + label.length).replace(/^[\s»:\u00bb]+/, '');
      if (rest.trim()) { mark(all[i], new RegExp(`(${label}[\\s»:\\u00bb]*)(\\S.*\\S|\\S)`), kind); continue; }
      for (let j = i + 1; j < all.length; j++) {   // the value is the next non-empty, non-separator text
        const s = all[j].nodeValue.replace(/[\s»\u00bb]+/g, '');
        if (s) { mark(all[j], /()(\S.*\S|\S)/, kind); break; }
      }
    }
  }
  for (const n of texts()) mark(n, /(S\/N:\s*)(\S+)/g, 'serial number');
  for (const n of texts()) mark(n, /(\()(X+\d{3,4})(\))/g, 'card digits');
  // The game voucher: a long run of letters and digits mixing both, on its own.
  for (const n of texts()) mark(n, /()(\b(?=[A-Za-z0-9]*\d)(?=[A-Za-z0-9]*[A-Za-z])[A-Za-z0-9]{16,40}\b)/g, 'voucher code');
  // Images: the barcode (inline cid:) and the remote product photos. Barcode becomes a black block; the rest go.
  let barcode = 0;
  for (const img of [...document.images]) {
    if ((img.getAttribute('src') || '').startsWith('cid:')) {
      const b = document.createElement('span');
      b.style.cssText = `display:inline-block;width:${img.width || 220}px;height:${img.height || 50}px;background:#000;`;
      img.replaceWith(b); barcode++;
    } else img.style.display = 'none';
  }
  counts['barcode'] = barcode;
  // The crop: from the store block to the payment line.
  const find = (s) => texts().find((n) => n.nodeValue.includes(s))?.parentElement;
  const top = find('Your store'), bottom = find('American Express') || find('Sale TOTAL');
  const r0 = top.getBoundingClientRect(), r1 = bottom.getBoundingClientRect();
  const clip = {x: 0, y: Math.max(0, r0.top + scrollY - 16), width: document.documentElement.scrollWidth,
                height: r1.bottom - r0.top + 30};
  // The rows the shots point at, relative to the crop, and their prices as printed (SKU, description, quantity, price
  // per, total). Only non-personal cells are read: the S/N lines are already redacted and are not read.
  const rel = (r) => ({x: r.left - clip.x, y: r.top + scrollY - clip.y, w: r.width, h: r.height});
  const rows = {};
  for (const [key, line] of Object.entries(CFG.lines)) {
    const cell = [...document.querySelectorAll('td')].find((td) => td.textContent.trim() === line.sku);
    const tr = cell?.closest('tr');
    if (!tr) continue;
    const cells = [...tr.querySelectorAll('td')].map((td) => td.childNodes[0]?.textContent?.trim() ?? '');
    rows[key] = {...line, box: rel(tr.getBoundingClientRect()), description: cells[1], quantity: cells[2],
                 price_per: cells[3], total: cells[4]};
  }
  const dateNode = texts().find((n) => n.nodeValue.includes(CFG.date_label));
  const dateRow = dateNode?.parentElement?.closest('tr');
  const dateVal = dateRow ? dateRow.textContent.replace(CFG.date_label, '').replace(/[»\s]+/g, ' ').trim() : null;
  return {counts, clip, rows, date: {value: dateVal, box: dateRow ? rel(dateRow.getBoundingClientRect()) : null}};
}, CFG);
// Capture only inside the viewport: size it to the crop and scroll the crop's top to the top of it.
const c = report.clip;
await page.setViewport({width: Math.ceil(c.width), height: Math.ceil(c.height), deviceScaleFactor: 2});
await page.evaluate((y) => window.scrollTo(0, y), c.y);
await new Promise((r) => setTimeout(r, 200));
await page.screenshot({path: out});
fs.writeFileSync(dataOut || out.replace(/\.png$/, '.json'), JSON.stringify({...report, network_requests_blocked: blocked,
  image: out, scale: 2, source: 'private/ (the user\'s Micro Center receipt email, not in git)'}, null, 1));
console.log(JSON.stringify(report.counts), 'blocked', blocked, 'clip', JSON.stringify(report.clip));
await browser.close();
