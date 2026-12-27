# Performance and fallback

A 3D page is finished when it is also good on a slow phone and without 3D. The samples use the names from the start code
in `GUIDE.md`.

## The page around the canvas

Text, links and the main button are HTML and come first. A still picture of the scene stands in until the first frame is
drawn, and stays when 3D fails.

```html
<section class="hero">
  <img class="poster" src="/images/harbour.webp" width="1600" height="900" alt="Night harbour with lanterns on wet stone" fetchpriority="high">
  <canvas class="scene" aria-hidden="true"></canvas>
  <div class="copy"><h1>…</h1><a href="/book">Book a table</a></div>
</section>
<style>
  .hero { position: relative; min-height: 100svh; }
  .poster, .scene { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
  .scene { opacity: 0; transition: opacity .6s; }
  .hero.live .scene { opacity: 1; }
  .copy { position: relative; }
  @media (prefers-reduced-motion: reduce) { .scene { transition: none; } }
</style>
```

- The picture carries the text alternative, so the canvas is hidden from screen readers. If the scene itself is the content
  (a product viewer), give the canvas `role="img"` and a label, and put its controls in real buttons next to it.
- Leave `touch-action` alone and never catch the wheel: the page must still scroll over the canvas. If people turn the
  object, use `touch-action: pan-y` and no zoom by wheel.
- Taste's lint reads the word `shadow` in scene code as a CSS shadow. Rename the variable; do not remove the shadow.
- Make the picture from the finished scene, so nothing jumps when it fades.

## Load late, start safely

```js
const hero = document.querySelector('.hero');
const canvas = hero.querySelector('.scene');
const showPoster = () => hero.classList.remove('live');

async function begin() {
  try {
    const { start } = await import('./scene.js');             // three.js is only downloaded here
    const world = await start(canvas);
    world.renderer.onDeviceLost = () => { world.renderer.setAnimationLoop(null); showPoster(); };
    hero.classList.add('live');
    return world;
  } catch (error) {                                           // no WebGPU, no WebGL 2, or the download failed
    console.info('3D is not available, showing the picture.', error);
    showPoster();
  }
}
const idle = window.requestIdleCallback ?? ((f) => setTimeout(f, 200));     // Safari has no requestIdleCallback
const world = await new Promise((done) => idle(() => done(begin())));
```

If the visitor has `Save-Data` on (`navigator.connection?.saveData`), keep the picture and offer a button that starts the
scene.

## Quality tiers

| | High | Medium | Low |
|---|---|---|---|
| Goal | 60 frames/s | 60 frames/s | 30 frames/s |
| Pixel ratio, at most | 2 | 1.5 | 1 |
| Shadow map | 2048 | 1024 | 512, or baked |
| Draw calls, about | 200 | 120 | 60 |
| Off | nothing | god rays, `GTAONode` | also bloom, planar reflection, live caustics |

These are starting numbers. Replace them with what you measure on the project's own scene. One measured example, a night
harbour with every technique in this guide, on an Apple laptop with a screen of pixel ratio 2, milliseconds per frame:

| | High, 82 draw calls | Medium, 56 | Low, 27 |
|---|---|---|---|
| WebGPU | 18 | 5 | 4 |
| WebGL 2 | 26 | 19 | 11 |

WebGL 2 needed 1.5 to 4 times as long, so it starts lower. Phones were not measured.

Start on high only with a mouse and WebGPU (`renderer.backend.isWebGPUBackend`), otherwise on medium. Measure, step down when it is too slow, and never step up again: a
page that switches back and forth is worse than either level.

```js
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const tiers = [
  { name: 'low', pixelRatio: 1, shadow: 512, slow: Infinity },
  { name: 'medium', pixelRatio: 1.5, shadow: 1024, slow: 24 },       // milliseconds per frame that count as too slow
  { name: 'high', pixelRatio: 2, shadow: 2048, slow: 20 },
];
let level = matchMedia('(pointer: coarse)').matches || !renderer.backend.isWebGPUBackend ? 1 : 2;
let times = [], last = 0, visible = true;

function applyTier() {
  const tier = tiers[level];
  renderer.setPixelRatio(Math.min(devicePixelRatio, tier.pixelRatio));
  if (!sun.shadow.map) sun.shadow.mapSize.set(tier.shadow, tier.shadow);   // only before the first frame: resizing it later fails
  // rebuild the image here: buildImage({ occlusion: level === 2, rays: level === 2, glow: level > 0 })
  times = [];
}

function frame(now) {
  const step = now - last;
  last = now;
  if (step < 250) times.push(step);                                  // longer gaps are pauses, not slow frames
  if (times.length === 120) {
    const middle = times.slice(30).sort((x, y) => x - y)[45];        // the first frames compile shaders
    if (middle > tiers[level].slow) { level--; applyTier(); } else times = [];
  }
  pipeline.render();
}

function updateLoop() {
  const play = visible && !document.hidden && !calm.matches;
  renderer.setAnimationLoop(play ? frame : null);
  if (!play) pipeline.render();                                      // one still picture
}
applyTier();
new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; updateLoop(); }).observe(canvas);
document.addEventListener('visibilitychange', updateLoop);
calm.addEventListener('change', updateLoop);
updateLoop();
```

With reduced motion, call `pipeline.render()` again when a texture or model arrives. The start code already does it after a
resize.

Give the visitor a pause button too when anything moves for more than five seconds; reduced motion alone is not enough.

## Leave nothing behind

Needed in every app with client-side routes: call it when the page or component goes away. React Three Fiber does most of
it by itself, but not for what you created outside its tree.

```js
function dispose() {
  renderer.setAnimationLoop(null);
  scene.traverse((object) => {
    object.geometry?.dispose();
    for (const material of [object.material].flat().filter(Boolean)) {
      for (const value of Object.values(material)) if (value?.isTexture) value.dispose();
      material.dispose();
    }
  });
  scene.environment?.dispose();
  sun.shadow.dispose();
  pipeline.outputNode.traverse((node) => node.dispose());            // the passes; pipeline.dispose() does not free them
  pipeline.dispose();
  renderer.dispose();
}
addEventListener('scene:leave', dispose, { once: true });
```

Also disconnect the observers, remove the listeners you added and call `mirror.dispose()` if you used a `reflector`. Three.js
keeps 2 geometries and 2 textures of its own; more than that is yours.

## Download size

- Import from `three/webgpu` and `three/tsl`, not also from `three`: that can add the whole WebGL renderer to the download.
- Build with a bundler. Three.js 0.188 publishes no minified files: straight from a CDN the harbour above loads 841 KB of
  compressed script.
- Models: Draco or Meshopt. Textures: KTX2, at most 2048 px, 1024 px for anything small. Load
  `threejs/threejs-asset-pipeline` and `threejs/threejs-loaders` for the commands.
- Noise, geometry and the grading cube made in code cost no download.

## Measure

- `renderer.info.render.drawCalls` and `.triangles` after one frame. Shadows, reflections and each image step count too.
- Frame time on a real phone and a real laptop. Headless Chrome may draw in software: print
  `(await navigator.gpu.requestAdapter()).info` first. The time between two frames stops at the screen's own rhythm. To see
  the real cost, stop the loop and time `renderer.updateFrame()`, the draw and `await device.queue.onSubmittedWorkDone()`.
- A screenshot from the command line: `chrome --headless=new --user-data-dir=<new folder> --window-size=1440,900 --timeout=8000
  --screenshot=out.png http://localhost:8000/`. Do not add `--virtual-time-budget` or `--use-angle=swiftshader`: a slow scene
  then never finishes (3 seconds against no picture after 30, same scene).
- WebGPU needs https or localhost. A phone that opens `http://` and your laptop's address gets WebGL 2.
- Slow? Halve the pixel ratio first. If that helps, the pixels are the cost: image steps, large transparent areas, noise. If
  not, it is the number of objects or JavaScript: merge, instance, move work into the shader.
- Two checks end every speed repair, also when the frame rate already looks good:
  - The pixel ratio has its cap: `renderer.setPixelRatio(Math.min(devicePixelRatio, 2))`. A screen of ratio 1 does not show you
    that it is missing.
  - Repeated shapes have few segments. Instancing saves draw calls, not triangles: a 40×30 sphere drawn 2,700 times is still
    6 million. Small on the screen, 24×16 or less is enough; compare the outline in a screenshot before and after.
- Test both paths: `new THREE.WebGPURenderer({ canvas, forceWebGL: true })` forces WebGL 2.
