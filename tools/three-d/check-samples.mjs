// Runs every ```js block of the design/three-d guide in a real browser, on WebGPU and on WebGL 2 (D-065, plan 3D-2).
// A block passes when it logs no error or warning, leaves a drawn canvas and, if it adds to the scene, visibly changes it.
// It does not judge the look: open the pictures from --out.
//   node tools/three-d/check-samples.mjs --three <unpacked three npm package> --playwright <folder with playwright> [--out <dir>] [--only <words>]
import { createServer } from 'node:http';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, extname, join, normalize, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import { deflateSync } from 'node:zlib';

const { values: opt } = parseArgs({ options: {
  three: { type: 'string' }, playwright: { type: 'string' }, out: { type: 'string' }, only: { type: 'string', default: '' } } });
if (!opt.three || !opt.playwright) { console.error('needs --three and --playwright'); process.exit(2); }
const { chromium } = createRequire(join(resolve(opt.playwright), 'package.json'))('playwright');
const three = resolve(opt.three);
const guide = join(dirname(fileURLToPath(import.meta.url)), '../../capabilities/design/three-d');
const version = JSON.parse(readFileSync(join(three, 'package.json'))).version;
if (opt.out) mkdirSync(opt.out, { recursive: true });

function blocks(file) {
  const out = [];
  let title = '', code = null;
  for (const line of readFileSync(join(guide, file), 'utf8').split('\n')) {
    if (code === null && /^#{1,3} /.test(line)) title = line.replace(/^#+ /, '');
    if (code === null && /^\s*```js$/.test(line)) code = [];
    else if (code !== null && /^\s*```$/.test(line)) { out.push({ file, title, code: code.join('\n') }); code = null; }
    else if (code !== null) code.push(line);
  }
  return out;
}
const [startBlock] = blocks('GUIDE.md');
const samples = ['surfaces', 'light-and-image', 'water', 'building-and-amount', 'performance-and-fallback']
  .flatMap((f) => blocks(`references/${f}.md`)).filter((b) => b.title.toLowerCase().includes(opt.only.toLowerCase()));

// Imports stay at the top of the module; the rest becomes a function that gets the names of the start code.
const asModule = (code) => {
  const imports = code.match(/^import [\s\S]*?;$/gm) ?? [];
  const body = imports.reduce((c, i) => c.replace(i, ''), code);
  return `${imports.join('\n')}\nexport default async ({ renderer, scene, camera, sun, pipeline, canvas }) => {\n${body}\n};`;
};

const whole = (sample) => sample.code.includes("import('./scene.js')");           // the page code starts the scene by itself

const crc = (buf) => { let c = ~0; for (const b of buf) { c ^= b; for (let k = 0; k < 8; k++) c = (c >>> 1) ^ (0xedb88320 & -(c & 1)); } return ~c >>> 0; };
function png(pixel, size = 256) {
  const raw = Buffer.alloc(size * (size * 3 + 1));
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    pixel(x / size * 2 * Math.PI, y / size * 2 * Math.PI).forEach((v, k) => { raw[y * (size * 3 + 1) + 1 + x * 3 + k] = Math.max(0, Math.min(255, v * 255)); });
  }
  const chunk = (type, data) => { const body = Buffer.concat([Buffer.from(type), data]); const n = Buffer.alloc(4), c = Buffer.alloc(4); n.writeUInt32BE(data.length); c.writeUInt32BE(crc(body)); return Buffer.concat([n, body, c]); };
  const head = Buffer.alloc(13); head.writeUInt32BE(size, 0); head.writeUInt32BE(size, 4); head.set([8, 2, 0, 0, 0], 8);
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', head), chunk('IDAT', deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]);
}
const bump = png((x, y) => [0, 1].map((k) => 0.5 + [[3, 2], [7, -5], [13, 11], [-19, 17]].reduce((s, w) => s + 0.07 * Math.cos(w[k] * x + w[1 - k] * y + w[0]), 0)).concat(0.95));
const images = {
  stone_color: png((x, y) => { const v = 0.45 + 0.1 * Math.sin(3 * x) * Math.sin(4 * y); return [v, v * 0.93, v * 0.85]; }),
  stone_normal: bump, water_normal: bump,
  stone_orm: png((x, y) => [0.7 + 0.3 * Math.sin(3 * x), 0.6 + 0.3 * Math.sin(4 * y), 0]),
};

const html = `<!doctype html><link rel="icon" href="data:,"><style>body{margin:0}.hero{width:800px;height:500px;position:relative}
canvas,.poster{position:absolute;inset:0;width:100%;height:100%}</style>
<script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/webgpu":"/three/build/three.webgpu.js","three/tsl":"/three/build/three.tsl.js","three/addons/":"/three/examples/jsm/"}}</script>
<section class="hero"><img class="poster" src="data:," alt=""><canvas class="scene"></canvas></section>`;
const types = { '.js': 'text/javascript', '.html': 'text/html', '.wasm': 'application/wasm' };
const server = createServer((req, res) => {
  // Each page has its own address: /<sample>/<renderer>/, so several can run at once.
  const [, n, kind, path] = normalize(decodeURIComponent(new URL(req.url, 'http://x').pathname)).match(/^(?:\/(\d+)\/(webgpu|webgl2))?(\/.*)$/);
  const sample = samples[n];
  const send = (type, body) => { res.writeHead(200, { 'content-type': type, 'cache-control': 'no-store' }); res.end(body); };
  if (path === '/') return send('text/html', html);
  if (path === '/sample.js') return send('text/javascript', whole(sample) ? sample.code + '\nwindow.world = world;' : asModule(sample.code));
  if (path === '/scene.js') return send('text/javascript', kind === 'webgl2' ? startBlock.code.replace('antialias: true', 'antialias: true, forceWebGL: true') : startBlock.code);
  const image = path.match(/^\/textures\/(\w+)\.webp$/);
  if (image && images[image[1]]) return send('image/png', images[image[1]]);
  try { if (path.startsWith('/three/')) return send(types[extname(path)] ?? 'application/octet-stream', readFileSync(join(three, path.slice(7)))); } catch { /* 404 below */ }
  res.writeHead(404); res.end();
}).listen(0, '127.0.0.1');
await new Promise((r) => server.on('listening', r));
const url = `http://127.0.0.1:${server.address().port}/`;

const browser = await chromium.launch({ channel: 'chromium', args: ['--enable-unsafe-webgpu', '--ignore-gpu-blocklist', '--use-angle=metal'] });
let failed = 0;
async function run(n, kind) {
  const sample = samples[n];
  const page = await browser.newPage({ viewport: { width: 800, height: 500 } });
  const said = [];
  page.on('console', (m) => { if (['error', 'warning'].includes(m.type())) said.push(m.text().split('\n').slice(0, 3).join(' ').slice(0, 400)); });
  page.on('pageerror', (e) => said.push(String(e).slice(0, 400)));
  let result = {};
  try {
    await page.goto(`${url}${n}/${kind}/`);
    result = await page.evaluate(async (whole) => {
      const wait = (frames, draw = () => {}) => new Promise((done) => { const f = () => { draw(); frames-- > 0 ? requestAnimationFrame(f) : done(); }; f(); });
      if (whole) {
        await import(new URL('sample.js', location.href).href);
        await wait(10);
        return { backend: window.world.renderer.backend.isWebGPUBackend ? 'webgpu' : 'webgl2', live: document.querySelector('.hero').classList.contains('live') };
      }
      const THREE = await import('three/webgpu');
      const canvas = document.querySelector('.scene');
      const world = await (await import(new URL('scene.js', location.href).href)).start(canvas);
      const floor = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), new THREE.MeshStandardNodeMaterial({ color: 0x77706a }));
      floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true;
      const box = new THREE.Mesh(new THREE.BoxGeometry(0.5, 1.4, 0.5), new THREE.MeshStandardNodeMaterial({ color: 0x5f7d8c }));
      box.position.set(-1.6, 0.7, -0.8); box.castShadow = box.receiveShadow = true;
      const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.12), new THREE.MeshStandardNodeMaterial({ emissive: 0xffa447, emissiveIntensity: 5 }));
      lamp.position.set(1.7, 0.5, 0.6);
      world.scene.add(floor, box, lamp);
      const pixels = () => { const c = document.createElement('canvas'); c.width = 200; c.height = 125; const g = c.getContext('2d'); world.pipeline.render(); g.drawImage(canvas, 0, 0, 200, 125); return g.getImageData(0, 0, 200, 125).data; };
      await wait(8, () => world.pipeline.render());
      const before = pixels();
      await (await import(new URL('sample.js', location.href).href)).default({ ...world, canvas });
      await wait(40, () => world.pipeline.render());
      const after = pixels(), later = (await wait(30, () => world.pipeline.render()), pixels());
      const differ = (a, b) => { let k = 0; for (let i = 0; i < a.length; i += 4) if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 12) k++; return Math.round(k / (a.length / 4) * 1000) / 10; };
      const draws = world.renderer.info.render.drawCalls;
      return { backend: world.renderer.backend.isWebGPUBackend ? 'webgpu' : 'webgl2', changed: differ(before, after), moves: differ(after, later), draws };
    }, whole(sample));
    const shot = await page.screenshot(opt.out ? { path: join(opt.out, `${String(n + 1).padStart(2, '0')}-${kind}.png`) } : {});
    result.drawn = await page.evaluate(async (data) => {                 // the start code has a dark background, the page is white
      const image = await createImageBitmap(await (await fetch(data)).blob());
      const g = new OffscreenCanvas(1, 1).getContext('2d');
      g.drawImage(image, 780, 20, 1, 1, 0, 0, 1, 1);
      return g.getImageData(0, 0, 1, 1).data[0] < 200;
    }, `data:image/png;base64,${shot.toString('base64')}`);
  } catch (e) { said.push(String(e).slice(0, 400)); }
  const sceneSample = !sample.file.includes('performance');
  const ok = !said.length && result.backend === kind && result.drawn && (whole(sample) ? result.live : !sceneSample || result.changed > 0.3);
  if (!ok) failed++;
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${n + 1} ${sample.file.slice(11)} · ${sample.title} ${JSON.stringify(result)}${[...new Set(said)].map((s) => '\n       ' + s).join('')}`);
  await page.close();
}
const jobs = ['webgpu', 'webgl2'].flatMap((kind) => samples.map((_, n) => [n, kind]));
await Promise.all([1, 2, 3, 4].map(async () => { while (jobs.length) await run(...jobs.shift()); }));
await browser.close();
server.close();
console.log(`three.js ${version}: ${samples.length} samples on 2 renderers, ${failed} failed`);
process.exit(failed ? 1 : 0);
