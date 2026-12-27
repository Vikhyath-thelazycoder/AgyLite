// web-3d's instrument: opens a finished page in a real browser and checks what a visitor gets. It never reads the page's code.
//   node measure.mjs --dir <page folder> --three <three npm package> --playwright <folder with playwright> --out <dir>
//                    --kind page|fix [--entry index.html] [--reference <original folder, for a fix>]
// Prints {checks: {name: true|false|null}, facts}; null = the check does not apply and is not counted. Milliseconds per
// frame belong to this computer: compare them inside one run only.
import { createServer } from 'node:http';
import { mkdirSync, readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { extname, join, normalize, resolve } from 'node:path';
import { parseArgs } from 'node:util';

const { values: opt } = parseArgs({ options: { dir: { type: 'string' }, three: { type: 'string' }, playwright: { type: 'string' }, out: { type: 'string' },
  kind: { type: 'string' }, entry: { type: 'string', default: 'index.html' }, reference: { type: 'string' } } });
if (!opt.dir || !opt.three || !opt.playwright || !opt.out || !opt.kind) { console.error('needs --dir, --three, --playwright, --out and --kind'); process.exit(2); }
const { chromium } = createRequire(join(resolve(opt.playwright), 'package.json'))('playwright');
mkdirSync(opt.out, { recursive: true });

const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml',
  '.webp': 'image/webp', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.avif': 'image/avif', '.woff2': 'font/woff2', '.wasm': 'application/wasm', '.glb': 'model/gltf-binary' };
async function serve(root) {
  const server = createServer((req, res) => {
    const path = normalize(decodeURIComponent(new URL(req.url, 'http://x').pathname));
    const file = path.endsWith('/') ? `${path}index.html` : path;
    const places = [join(root, file)];
    const at = file.indexOf('/node_modules/three/');
    if (at >= 0) places.push(join(opt.three, file.slice(at + '/node_modules/three/'.length)));
    for (const place of file.split('/').some((p) => p.startsWith('.')) ? [] : places) {
      try { const body = readFileSync(place); res.writeHead(200, { 'content-type': types[extname(place)] ?? 'application/octet-stream', 'cache-control': 'no-store' }); return res.end(body); } catch { /* next place */ }
    }
    res.writeHead(404); res.end();
  }).listen(0, '127.0.0.1');
  await new Promise((r) => server.on('listening', r));
  return { url: `http://127.0.0.1:${server.address().port}/`, close: () => server.close() };
}
const site = await serve(resolve(opt.dir));
const original = opt.reference && await serve(resolve(opt.reference));

const args = ['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', ...(process.platform === 'darwin' ? ['--use-angle=metal'] : [])];
const browser = await chromium.launch({ channel: 'chromium', args });

// Counts draw calls and pictures sent to the graphics chip, whichever API the page uses.
const counters = () => {
  const n = window.__n = { draws: 0 };
  const count = (type, names) => { for (const name of names) { const was = type?.prototype[name]; if (was) type.prototype[name] = function (...a) { n.draws++; return was.apply(this, a); }; } };
  for (const type of [window.WebGLRenderingContext, window.WebGL2RenderingContext]) count(type, ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced', 'drawRangeElements']);
  for (const type of [window.GPURenderPassEncoder, window.GPURenderBundleEncoder]) count(type, ['draw', 'drawIndexed', 'drawIndirect', 'drawIndexedIndirect']);
};
const noGpu = () => Object.defineProperty(navigator, 'gpu', { value: undefined });
const no3d = () => {
  Object.defineProperty(navigator, 'gpu', { value: undefined });
  const was = HTMLCanvasElement.prototype.getContext;
  HTMLCanvasElement.prototype.getContext = function (kind, ...a) { return /webgl|webgpu/.test(kind) ? null : was.call(this, kind, ...a); };
};
const CDN = /^https:\/\/(?:cdn\.jsdelivr\.net\/npm|unpkg\.com|esm\.sh)\/three@[\d.]+\//;

async function open(url, { size = [1440, 900], scale = 1, init = [], where = browser, settle = 3500, ...context } = {}) {
  const page = await (await where.newContext({ viewport: { width: size[0], height: size[1] }, deviceScaleFactor: scale, ...context })).newPage();
  page.errors = new Set();
  page.thrown = new Set();
  page.on('console', (m) => { if (m.type() === 'error') page.errors.add(m.text().slice(0, 300)); });
  page.on('pageerror', (e) => { page.errors.add(String(e).slice(0, 300)); page.thrown.add(String(e).slice(0, 300)); });
  await page.route(CDN, (route) => {
    try { return route.fulfill({ body: readFileSync(join(opt.three, new URL(route.request().url()).pathname.replace(/^.*?three@[\d.]+\//, ''))), contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' } }); } catch { return route.continue(); }
  });
  for (const script of [counters, ...init]) await page.addInitScript(script);
  await page.goto(url + opt.entry, { waitUntil: 'load', timeout: 60000 });
  await page.waitForTimeout(settle);
  return page;
}
const close = (page) => page.context().close();
const bigCanvas = (page) => page.evaluate(() => {
  const c = [...document.querySelectorAll('canvas')].map((el) => ({ el, r: el.getBoundingClientRect() })).sort((a, b) => b.r.width * b.r.height - a.r.width * a.r.height)[0];
  return c && { x: c.r.x, y: c.r.y, width: c.r.width, height: c.r.height, pixels: c.el.width, wide: c.r.width / innerWidth };
});
const wide = (page) => page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
const draws = (page) => page.evaluate(() => window.__n.draws);
const png = (page) => page.screenshot({ timeout: 60000 });

const lab = await browser.newPage();
const pixels = `async (s) => { const i = await createImageBitmap(await (await fetch('data:image/png;base64,' + s)).blob()); const g = new OffscreenCanvas(480, Math.round(480 * i.height / i.width)).getContext('2d'); g.drawImage(i, 0, 0, g.canvas.width, g.canvas.height); return g.getImageData(0, 0, g.canvas.width, g.canvas.height).data; }`;
// Share of the picture (in %) that differs clearly, and the mean difference per colour channel (0-255).
const differ = (a, b) => lab.evaluate(`(async () => { const read = ${pixels}; const [x, y] = [await read(${JSON.stringify(a.toString('base64'))}), await read(${JSON.stringify(b.toString('base64'))})];
  let n = 0, sum = 0; for (let i = 0; i < x.length; i += 4) { const d = Math.abs(x[i] - y[i]) + Math.abs(x[i + 1] - y[i + 1]) + Math.abs(x[i + 2] - y[i + 2]); sum += d; if (d > 24) n++; }
  return { share: Math.round(n / x.length * 4 * 10000) / 100, mean: Math.round(sum / x.length * 4 / 3 * 100) / 100 }; })()`);
// How many clearly different colours a picture has: an empty canvas has one.
const colours = (a) => lab.evaluate(`(async () => { const x = await (${pixels})(${JSON.stringify(a.toString('base64'))}); const seen = new Set(); for (let i = 0; i < x.length; i += 4) seen.add((x[i] >> 4) * 256 + (x[i + 1] >> 4) * 16 + (x[i + 2] >> 4)); return seen.size; })()`);

const checks = {}, facts = { errors: {} };
async function pool(jobs, width) { await Promise.all(Array.from({ length: width }, async () => { while (jobs.length) await jobs.shift()(); })); }
const guard = (names, job) => async () => { try { await job(); } catch (e) { for (const n of names) checks[n] ??= false; facts.errors[names[0]] = [String(e).slice(0, 300)]; } };

async function scene(kind, init) {
  const page = await open(site.url, { init });
  const canvas = await bigCanvas(page), before = await draws(page), first = await png(page);
  await page.waitForTimeout(1500);
  const second = await png(page), moved = await differ(first, second);
  facts[kind] = { canvas, colours: await colours(first), moved: moved.share, draws: await draws(page) - before };
  if (page.errors.size) facts.errors[kind] = [...page.errors];
  checks[`${kind}_no_errors`] = !page.errors.size;
  checks[`${kind}_scene_drawn`] = !!canvas && canvas.wide > 0.4 && before > 0 && facts[kind].colours > 12;
  return { page, first, second, canvas };
}
const shot = (page, name) => page.screenshot({ path: join(opt.out, name), type: 'jpeg', quality: 82, timeout: 60000 });

async function offScreen(page) {
  await page.evaluate(() => scrollTo(0, document.documentElement.scrollHeight));
  await page.waitForTimeout(900);
  const left = await page.evaluate(() => [...document.querySelectorAll('canvas')].some((c) => { const r = c.getBoundingClientRect(); return r.bottom > 0 && r.top < innerHeight && r.width > 0; }));
  const from = await draws(page);
  await page.waitForTimeout(700);
  const more = await draws(page) - from;
  facts.offscreen_draws = more;
  return left ? null : more === 0;                             // a scene behind the whole page never leaves the screen
}

// Runs alone: another job on the graphics chip changes the result. A steady 60 pictures a second reads as 16.7 to 17.4 ms.
async function speed(url) {
  const fast = await chromium.launch({ channel: 'chromium', args: [...args, '--disable-gpu-vsync', '--disable-frame-rate-limit'] });
  try {
    const page = await open(url, { scale: 2, where: fast });
    return await page.evaluate(async () => {
      const times = [], before = window.__n.draws, until = performance.now() + 5000;
      let last = await new Promise(requestAnimationFrame);
      while (times.length < 240 && performance.now() < until) { const now = await new Promise(requestAnimationFrame); times.push(now - last); last = now; }
      if (times.length < 20) throw new Error(`only ${times.length} frames in 5 s`);
      const draws = window.__n.draws - before, sorted = [...times].sort((a, b) => a - b), all = times.reduce((a, b) => a + b, 0);
      return { ms: Math.round(all / times.length * 10) / 10, slowest5: Math.round(sorted[Math.floor(sorted.length * 0.95)] * 10) / 10, draws: Math.round(draws / times.length) };
    });
  } finally { await fast.close(); }
}

if (opt.kind === 'page') {
  await pool([
    guard(['webgpu_no_errors', 'webgpu_scene_drawn', 'moves', 'scrolls_over_canvas', 'stops_off_screen'], async () => {
      const { page, canvas } = await scene('webgpu', []);
      checks.moves = facts.webgpu.moved > 0.3;
      await shot(page, 'fold-1440-a.jpg');
      await page.waitForTimeout(2000);
      await shot(page, 'fold-1440-b.jpg');
      if (canvas) await page.mouse.move(Math.min(1400, canvas.x + canvas.width / 2), Math.max(5, Math.min(890, canvas.y + canvas.height / 2)));
      await page.mouse.wheel(0, 500);
      await page.waitForTimeout(900);
      checks.scrolls_over_canvas = await page.evaluate(() => scrollY > 200);
      const height = await page.evaluate(() => document.documentElement.scrollHeight);
      for (let i = 1; i <= 4 && i * 850 < height; i++) { await page.evaluate((y) => scrollTo(0, y), i * 850); await page.waitForTimeout(900); await shot(page, `page-0${i}.jpg`); }
      checks.stops_off_screen = await offScreen(page);
      await close(page);
    }),
    guard(['webgl_no_errors', 'webgl_scene_drawn'], async () => { const { page } = await scene('webgl', [noGpu]); await shot(page, 'fold-1440-webgl.jpg'); await close(page); }),
    guard(['phone_fits'], async () => {
      const page = await open(site.url, { size: [390, 844], scale: 2, isMobile: true, hasTouch: true });
      await shot(page, 'fold-390.jpg');
      if (page.errors.size) facts.errors.phone = [...page.errors];
      checks.phone_fits = await wide(page) <= 0 && !page.errors.size && await colours(await png(page)) > 12;
      await close(page);
    }),
    guard(['no_3d_content', 'no_3d_picture'], async () => {
      const page = await open(site.url, { init: [no3d] });
      const seen = await page.evaluate(() => {
        const shows = (el) => { const r = el.getBoundingClientRect(); return el.checkVisibility({ opacityProperty: true, visibilityProperty: true }) && r.width > 20 && r.height > 10; };
        const button = [...document.querySelectorAll('a, button, input[type=submit]')].some((el) => shows(el) && /book|reserv|seat|spot|place|night|evening|date/i.test(el.textContent + (el.value ?? '')));
        const big = (el) => { const r = el.getBoundingClientRect(); return shows(el) && r.top < innerHeight && Math.min(r.width, innerWidth) * Math.min(r.height, innerHeight) > innerWidth * innerHeight * 0.25; };
        const picture = [...document.querySelectorAll('body *, body')].some((el) => big(el) && (/url\(|gradient/.test(getComputedStyle(el).backgroundImage) || el.tagName === 'svg' || (el.tagName === 'IMG' && el.naturalWidth > 200)));
        return { heading: [...document.querySelectorAll('h1')].some(shows), button, picture };
      });
      await shot(page, 'without-3d.jpg');
      facts.no3d = { ...seen, thrown: [...page.thrown] };
      checks.no_3d_content = seen.heading && seen.button && !page.thrown.size;
      checks.no_3d_picture = seen.picture;
      await close(page);
    }),
    guard(['reduced_motion_still'], async () => {
      const page = await open(site.url, { reducedMotion: 'reduce' }), a = await png(page);
      await page.waitForTimeout(1500);
      facts.reduced_moved = (await differ(a, await png(page))).share;
      checks.reduced_motion_still = facts.reduced_moved <= 0.3;
      await close(page);
    }),
  ], 2);
  await guard(['frame_60'], async () => { facts.speed = await speed(site.url); checks.frame_60 = facts.speed.draws > 0 && facts.speed.ms <= 18; })();
} else {
  const words = (page) => page.evaluate(() => document.body.innerText.replace(/\s+/g, ' ').trim());
  const before = await open(original.url), was = await png(before), text = await words(before);
  await before.screenshot({ path: join(opt.out, 'before.jpg'), type: 'jpeg', quality: 82 });
  await close(before);
  await guard(['webgpu_no_errors', 'webgpu_scene_drawn', 'looks_the_same', 'still_moves', 'text_unchanged', 'stops_off_screen'], async () => {
    const { page, first } = await scene('webgpu', []);
    await shot(page, 'after.jpg');
    facts.look = await differ(was, first);
    checks.looks_the_same = facts.look.mean <= 4;
    checks.still_moves = facts.webgpu.moved > 0.3;
    checks.text_unchanged = await words(page) === text;
    checks.stops_off_screen = await offScreen(page);
    await close(page);
  })();
  await guard(['pixel_ratio_capped'], async () => {
    const page = await open(site.url, { size: [800, 600], scale: 3 }), c = await bigCanvas(page);
    checks.pixel_ratio_capped = !!c && c.pixels <= c.width * 2.05;
    await close(page);
  })();
  await guard(['draw_calls_down', 'frame_60', 'three_times_faster'], async () => {
    facts.speed_before = await speed(original.url);
    facts.speed = await speed(site.url);
    checks.draw_calls_down = facts.speed.draws > 0 && facts.speed.draws <= facts.speed_before.draws / 10;
    checks.frame_60 = facts.speed.draws > 0 && facts.speed.ms <= 18;
    checks.three_times_faster = facts.speed.draws > 0 && facts.speed.ms * 3 <= facts.speed_before.ms;
  })();
}
await browser.close();
site.close();
original?.close?.();
console.log(JSON.stringify({ checks, facts }));
