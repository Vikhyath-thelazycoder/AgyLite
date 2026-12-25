// The page works without this file. It adds the reveals and, when the browser can, the live harbour.
// For measuring: ?tier=low|medium|high fixes the tier, ?webgl forces WebGL 2, ?off=bloom,fog leaves techniques out,
// ?stats shows frame time, ?t=5 holds the scene at one moment.
const params = new URLSearchParams(location.search);
const $ = (selector) => document.querySelector(selector);

const seen = new IntersectionObserver((entries) => {
  for (const { isIntersecting, target } of entries) if (isIntersecting) { target.classList.add('is-in'); seen.unobserve(target); }
}, { threshold: 0.01 });
document.querySelectorAll('[data-reveal]').forEach((el) => seen.observe(el));

const pin = $('.pin');
const steps = new IntersectionObserver((entries) => {
  for (const { isIntersecting, target } of entries) if (isIntersecting) pin.dataset.step = target.dataset.marker;
}, { rootMargin: '-50% 0px -50% 0px' });
document.querySelectorAll('[data-marker]').forEach((el) => steps.observe(el));

const hero = $('.hero'), canvas = $('.scene'), snuff = $('.snuff'), pause = $('.pause'), stats = $('.stats');
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const SLOW = { low: Infinity, medium: 24, high: 20 };           // milliseconds per frame that count as too slow
const DOWN = { high: 'medium', medium: 'low' };

function showPicture() {
  hero.classList.remove('live');
  snuff.hidden = pause.hidden = true;
}

async function begin() {
  const fixed = params.get('tier');
  let tier = fixed ?? (matchMedia('(pointer: coarse)').matches ? 'medium' : 'high');
  const { start } = await import('./scene.js');                 // three.js is only downloaded here
  const world = await start(canvas, { tier, off: new Set((params.get('off') ?? '').split(',').filter(Boolean)), forceWebGL: params.has('webgl') });
  const { renderer } = world;
  if (!fixed && tier === 'high' && !renderer.backend.isWebGPUBackend) world.setTier(tier = 'medium');   // about twice as slow there
  renderer.onDeviceLost = () => { renderer.setAnimationLoop(null); showPicture(); };

  const held = params.has('t') ? Number(params.get('t')) : null;
  let seconds = held ?? 4, last = 0, times = [], visible = true, paused = false;

  function frame(now) {
    const step = now - last;
    last = now;
    if (step < 250) {
      times.push(step);
      if (held === null) seconds += step / 1000;                // the scene continues where it stopped after a pause
    }
    if (times.length === 120) {
      const middle = times.slice(30).sort((a, b) => a - b)[45];
      if (params.has('stats')) stats.textContent = `${middle.toFixed(1)} ms, ${Math.round(1000 / middle)} frames/s\n${tier}, ${renderer.backend.isWebGPUBackend ? 'WebGPU' : 'WebGL 2'}, ${canvas.width} × ${canvas.height}`;
      times = [];
      if (!fixed && middle > SLOW[tier]) world.setTier(tier = DOWN[tier]);
    }
    world.update(seconds, Math.min(step, 50) / 1000);
    world.draw();
  }
  function play() {
    const moving = visible && !document.hidden && !calm.matches && !paused;
    last = performance.now();
    times = [];
    renderer.setAnimationLoop(moving ? frame : null);
    if (!moving) still();
  }
  function still() { world.update(seconds); world.draw(); }

  new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; play(); }).observe(canvas);
  document.addEventListener('visibilitychange', play);
  calm.addEventListener('change', () => { pause.hidden = calm.matches; play(); });
  hero.addEventListener('pointermove', (e) => {
    if (e.pointerType !== 'mouse') return;
    world.pointer.set(e.clientX / hero.clientWidth * 2 - 1, 1 - e.clientY / hero.clientHeight * 2);
  });
  snuff.addEventListener('click', () => {
    world.candlesLit = !world.candlesLit;
    snuff.textContent = world.candlesLit ? 'Blow out the candles' : 'Light the candles';
    if (calm.matches || paused) still();
  });
  pause.addEventListener('click', () => {
    paused = !paused;
    pause.textContent = paused ? 'Play' : 'Pause';
    play();
  });
  snuff.hidden = false;
  pause.hidden = calm.matches;
  stats.hidden = !params.has('stats');
  play();
  hero.classList.add('live');
  return world;
}

const run = () => {
  window.harbour = begin().catch((error) => {                   // no WebGPU and no WebGL 2, or the download failed
    console.info('3D is not available, showing the picture.', error);
    showPicture();
  });
};
if (navigator.connection?.saveData) {                           // the visitor asked for small downloads: let them choose
  snuff.textContent = 'Start the live view';
  snuff.hidden = false;
  snuff.addEventListener('click', (e) => { e.stopImmediatePropagation(); snuff.hidden = true; snuff.textContent = 'Blow out the candles'; run(); }, { once: true });
} else (window.requestIdleCallback ?? ((f) => setTimeout(f, 200)))(run);
