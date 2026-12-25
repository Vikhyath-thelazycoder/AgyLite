// Checks the harbour page, which proves the design/three-d guide (D-065, plan 3D-4), in a real browser.
//   node tools/three-d/check-page.mjs --three <unpacked three npm package> --playwright <folder with playwright> --out <dir> [--only pages,switches,behaviour,speed]
// It does not judge the look: open the pictures in --out. Frame times are for the graphics chip it prints, not for a phone.
import { createServer } from 'node:http';
import { mkdirSync, readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, extname, join, normalize, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import { brotliCompressSync } from 'node:zlib';

const { values: opt } = parseArgs({ options: { three: { type: 'string' }, playwright: { type: 'string' }, out: { type: 'string' },
  only: { type: 'string', default: 'pages,switches,behaviour,speed' } } });
if (!opt.three || !opt.playwright || !opt.out) { console.error('needs --three, --playwright and --out'); process.exit(2); }
const { chromium } = createRequire(join(resolve(opt.playwright), 'package.json'))('playwright');
const root = join(dirname(fileURLToPath(import.meta.url)), 'harbour');
mkdirSync(opt.out, { recursive: true });
const CDN = /^https:\/\/cdn\.jsdelivr\.net\/npm\/three@[\d.]+\//;
const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.webp': 'image/webp' };
const server = createServer((req, res) => {
  const path = normalize(new URL(req.url, 'http://x').pathname);
  try { const body = readFileSync(join(root, path === '/' ? 'index.html' : path)); res.writeHead(200, { 'content-type': types[extname(path)] ?? 'text/html' }); res.end(body); }
  catch { res.writeHead(404); res.end(); }
}).listen(0, '127.0.0.1');
await new Promise((r) => server.on('listening', r));
const url = `http://127.0.0.1:${server.address().port}/`;
const args = ['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--use-angle=metal'];
const browser = await chromium.launch({ channel: 'chromium', args });

let failed = 0;
const say = (ok, name, facts = '') => { if (!ok) failed++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${name} ${typeof facts === 'string' ? facts : JSON.stringify(facts)}`); };
async function open(query, { size = [1440, 900], scale = 1, in: where = browser, cdn = true, wait = true, ...context } = {}) {
  const page = await (await where.newContext({ viewport: { width: size[0], height: size[1] }, deviceScaleFactor: scale, ...context })).newPage();
  page.said = new Set();
  page.bytes = 0;
  page.on('console', (m) => { if (['error', 'warning'].includes(m.type())) page.said.add(m.text().slice(0, 300)); });
  page.on('pageerror', (e) => page.said.add(String(e).slice(0, 300)));
  await page.route(CDN, (route) => {
    if (!cdn) return route.abort();
    const body = readFileSync(join(opt.three, route.request().url().replace(CDN, '')));
    page.bytes += brotliCompressSync(body, { params: { 1: 5 } }).length;
    return route.fulfill({ body, contentType: 'text/javascript', headers: { 'access-control-allow-origin': '*' } });
  });
  if (context.initScript) await page.addInitScript(context.initScript);
  await page.goto(url + query);
  if (wait) { await page.waitForFunction(() => window.harbour, null, { timeout: 30000 }); await page.evaluate(async () => { await window.harbour; }); await page.waitForTimeout(1200); }
  return page;
}
const close = (page) => page.context().close();
const frames = (page) => page.evaluate(async () => (await window.harbour).renderer.info.calls);
const backend = (page) => page.evaluate(async () => (await window.harbour)?.renderer.backend.isWebGPUBackend ? 'webgpu' : 'webgl2');
async function pool(jobs, width) { await Promise.all(Array.from({ length: width }, async () => { while (jobs.length) await jobs.shift()(); })); }
const wants = (part) => opt.only.split(',').includes(part);

if (wants('pages')) await pool([[1440, 900], [768, 1024], [390, 844]].flatMap((size) => ['webgpu', 'webgl2'].map((kind) => async () => {
  const page = await open(kind === 'webgl2' ? '?webgl' : '', { size });
  const facts = await page.evaluate(() => ({ live: document.querySelector('.hero').classList.contains('live'), wide: document.documentElement.scrollWidth - innerWidth }));
  await page.screenshot({ path: join(opt.out, `page-${size[0]}-${kind}.png`) });
  say(facts.live && facts.wide <= 0 && (await backend(page)) === kind && !page.said.size, `page ${size[0]} ${kind}`, [...page.said].join(' | '));
  await close(page);
})), 3);

if (wants('switches')) {
  const { TECHNIQUES } = { TECHNIQUES: readFileSync(join(root, 'scene.js'), 'utf8').match(/TECHNIQUES = \[([\s\S]*?)\]/)[1].match(/\w+/g) };
  const blank = await browser.newPage();
  for (const kind of ['webgpu', 'webgl2']) {
    const shot = async (off) => {
      const page = await open(`?t=5&tier=high&off=${off}${kind === 'webgl2' ? '&webgl' : ''}`, { size: [1200, 760] });
      const png = await page.locator('.hero').screenshot({ path: join(opt.out, `off-${off || 'none'}-${kind}.png`) });
      const said = [...page.said];
      await close(page);
      return { png: png.toString('base64'), said };
    };
    const differ = (a, b) => blank.evaluate(async ([a, b]) => {
      const read = async (s) => { const i = await createImageBitmap(await (await fetch(`data:image/png;base64,${s}`)).blob()); const g = new OffscreenCanvas(i.width, i.height).getContext('2d'); g.drawImage(i, 0, 0); return g.getImageData(0, 0, i.width, i.height).data; };
      const [x, y] = await Promise.all([read(a), read(b)]);
      let n = 0;
      for (let i = 0; i < x.length; i += 4) if (Math.abs(x[i] - y[i]) + Math.abs(x[i + 1] - y[i + 1]) + Math.abs(x[i + 2] - y[i + 2]) > 24) n++;
      return Math.round(n / x.length * 4 * 10000) / 100;
    }, [a, b]);
    const [base, again] = await Promise.all([shot(''), shot('')]);
    const noise = await differ(base.png, again.png);
    // god rays need the shadow map, so "no shadows" is compared with "no rays"
    const rays = await shot('rays');
    await pool(TECHNIQUES.map((off) => async () => {
      const { png, said } = await shot(off);
      const changed = await differ((off === 'shadows' ? rays : base).png, png);
      say(changed > Math.max(0.1, noise * 2) && !said.length, `without ${off} ${kind}`, `${changed}% of the picture changes (noise ${noise}%) ${said.join(' | ')}`);
    }), 4);
  }
  await blank.close();
}

if (wants('behaviour')) await pool([
  async () => {
    const page = await open('', { reducedMotion: 'reduce' }), before = await frames(page);
    await page.waitForTimeout(700);
    say(before === await frames(page) && before > 0 && !page.said.size, 'reduced motion: one still picture');
    await page.screenshot({ path: join(opt.out, 'reduced.png') });
    await close(page);
  },
  ...[['no WebGPU and no WebGL', { initScript: () => { Object.defineProperty(navigator, 'gpu', { value: undefined }); HTMLCanvasElement.prototype.getContext = () => null; } }], ['three.js download blocked', { cdn: false }]].map(([name, how]) => async () => {
    const page = await open('', how);
    const facts = await page.evaluate(() => ({ live: document.querySelector('.hero').classList.contains('live'), poster: document.querySelector('.poster').naturalWidth, snuff: document.querySelector('.snuff').hidden, button: document.querySelector('.offer .button').getBoundingClientRect().height }));
    await page.click('.offer .button');
    await page.waitForTimeout(300);
    const errors = [...page.said].filter((s) => !/ERR_FAILED|WebGPU is not available/.test(s));   // the block itself
    say(!facts.live && facts.poster > 0 && facts.snuff && facts.button > 40 && await page.evaluate(() => scrollY > 500) && !errors.length, `3D off (${name}): picture, text and button`, errors.join(' | '));
    await close(page);
  }),
  async () => {
    const page = await open('');
    await page.mouse.move(600, 450);
    await page.mouse.wheel(0, 3000);
    await page.waitForTimeout(500);
    const y = await page.evaluate(() => scrollY), before = await frames(page);
    await page.waitForTimeout(500);
    say(y > 1000 && before === await frames(page), 'wheel scrolls over the canvas, and off screen it stops drawing');
    await page.evaluate(() => scrollTo(0, 0));
    await page.waitForTimeout(500);
    await page.focus('.snuff');
    await page.keyboard.press('Enter');
    await page.waitForTimeout(1200);
    await page.screenshot({ path: join(opt.out, 'candles-out.png') });
    say(await page.textContent('.snuff') === 'Light the candles' && await frames(page) > before, 'comes back on screen, candles go out from the keyboard');
    await page.click('.pause');
    const held = await frames(page);
    await page.waitForTimeout(400);
    say(held === await frames(page) && await page.textContent('.pause') === 'Play', 'the pause button stops the scene');
    await close(page);
  },
  ...['', '&webgl'].map((gl) => async () => {
    const page = await open(`?t=5${gl}`);
    const memory = await page.evaluate(async (gl) => {
      (await window.harbour).dispose();
      const { start } = await import(new URL('scene.js', location.href).href), seen = [];
      for (let i = 0; i < 3; i++) {
        const canvas = document.createElement('canvas');
        canvas.style.cssText = 'width:600px;height:400px';
        document.body.append(canvas);
        const world = await start(canvas, { forceWebGL: gl });
        for (let k = 0; k < 4; k++) { world.draw(); await new Promise(requestAnimationFrame); }
        const count = () => world.renderer.info.memory.textures, high = count();
        for (const tier of ['low', 'high']) { world.setTier(tier); for (let k = 0; k < 4; k++) { world.draw(); await new Promise(requestAnimationFrame); } }
        const again = count();                                 // changing the tier must not leave the old passes behind
        world.dispose();
        canvas.remove();
        const { geometries, textures } = world.renderer.info.memory;
        seen.push({ geometries, textures, high, again });
      }
      return seen;
    }, !!gl);
    say(memory.every((m) => m.geometries <= 2 && m.textures <= 2 && m.again <= m.high) && !page.said.size, `memory after changing tier and leaving three times ${gl ? 'webgl2' : 'webgpu'}`, { left: memory, said: [...page.said] });
    await close(page);
  }),
], 3);

if (wants('speed')) for (const kind of ['webgpu', 'webgl2']) for (const tier of ['high', 'medium', 'low']) {
  // one frame at a time, waiting until the graphics card has finished it: the display's own rhythm does not count
  const page = await open(`?tier=${tier}${kind === 'webgl2' ? '&webgl' : ''}`, { scale: 2 });
  const facts = await page.evaluate(async () => {
    const world = await window.harbour, { renderer } = world, { backend } = renderer, times = [];
    renderer.setAnimationLoop(null);
    renderer.frameAutoUpdate = false;
    const finish = backend.isWebGPUBackend ? () => backend.device.queue.onSubmittedWorkDone()
      : () => backend.gl.readPixels(0, 0, 1, 1, backend.gl.RGBA, backend.gl.UNSIGNED_BYTE, new Uint8Array(4));
    let draws, triangles;
    for (let i = 0; i < 100; i++) {
      await new Promise((r) => setTimeout(r));
      const from = performance.now();
      renderer.updateFrame();
      world.update(5 + i / 60, 1 / 60);
      world.draw();
      ({ drawCalls: draws, triangles } = renderer.info.render);
      await finish();
      if (i >= 20) times.push(performance.now() - from);
    }
    times.sort((a, b) => a - b);
    const info = backend.isWebGPUBackend ? (await navigator.gpu.requestAdapter()).info : null;
    return { ms: +times[40].toFixed(1), slowest5: +times[76].toFixed(1), draws, triangles, pixels: `${renderer.domElement.width}x${renderer.domElement.height}`, chip: info ? `${info.vendor} ${info.architecture}` : undefined };
  });
  say(!page.said.size && facts.ms > 0.5, `speed ${kind} ${tier}`, { ...facts, threeKB: Math.round(page.bytes / 1024), said: [...page.said] });
  await close(page);
}
await browser.close();
server.close();
console.log(`${failed} failed`);
process.exit(failed ? 1 : 0);
