---
name: design-three-d
description: Build or fix a 3D scene on a web page with three.js - choose the renderer, light it, pick effects the scene has a reason for, keep it fast on phones, and leave a complete page where 3D does not run.
---

# 3D on the web

Tested with three.js 0.188.0. Names change often: check the installed version, and if it differs, look the names up in
`node_modules/three` before you use a recipe.

1. **Look at the project first.**
   - An existing scene keeps its renderer and its way of working. Do not move a `WebGLRenderer` project to WebGPU to add one
     effect; load `threejs/threejs-postprocessing` or `threejs/threejs-shaders` for that API.
   - React: React Three Fiber (load `threejs/threejs-react-three-fiber`). The recipes below still apply to materials and image.
   - Ask before adding three.js to a project that does not have it.
2. **Say what the scene is for** in one sentence: the place, the time of day, the main object, where the light comes from.
   Every effect must follow from that sentence. No reason for 3D? Say so and suggest a picture or a video.
3. **Start with this.** `WebGPURenderer` picks WebGPU and falls back to WebGL 2 by itself.

   ```js
   // scene.js - loaded with import() after the text of the page is visible
   import * as THREE from 'three/webgpu';
   import { pass } from 'three/tsl';

   export async function start(canvas) {
     const renderer = new THREE.WebGPURenderer({ canvas, antialias: true });
     await renderer.init();                                   // fails when there is no WebGPU and no WebGL 2
     renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
     renderer.toneMapping = THREE.ACESFilmicToneMapping;
     renderer.shadowMap.enabled = true;

     const scene = new THREE.Scene();
     scene.background = new THREE.Color(0x1b2733);
     const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 100);
     camera.position.set(3.2, 2.2, 5);
     camera.lookAt(0, 0.8, 0);

     const sun = new THREE.DirectionalLight(0xffe2b8, 3);
     sun.position.set(4, 6, 3);
     sun.castShadow = true;
     scene.add(sun, new THREE.HemisphereLight(0x9db7cc, 0x2a241d, 0.6));

     const pipeline = new THREE.RenderPipeline(renderer);
     pipeline.outputNode = pass(scene, camera);

     const fit = () => {
       const { clientWidth: w, clientHeight: h } = canvas;
       if (!w || !h) return;
       renderer.setSize(w, h, false);
       camera.aspect = w / h;
       camera.updateProjectionMatrix();
       pipeline.render();                                     // resizing clears the canvas
     };
     new ResizeObserver(fit).observe(canvas);
     fit();
     return { renderer, scene, camera, sun, pipeline };
   }
   ```

4. **Always do the base look.** It is cheap and does most of the work. Open the recipe before you write the code.

   | Technique | Recipe |
   |---|---|
   | PBR materials; normal, roughness and occlusion maps; fresnel rim light on the subject | [surfaces](references/surfaces.md) |
   | One soft directional shadow; ACES tone mapping; colour grading that follows the page palette | [light and image](references/light-and-image.md) |

5. **Add an effect only when the scene has a reason for it.** Two or three done well beat ten.

   | Effect | Reason | Cost | Recipe |
   |---|---|---|---|
   | Procedural noise | Stone, wood, clouds, terrain | Low to medium | surfaces |
   | Subsurface scattering | Wax, skin, leaves, marble with light behind | Medium | surfaces |
   | Emissive light and bloom | A lamp, screen or fire you can see | Medium | light and image |
   | Volumetric fog | Depth, night, damp air | Low | light and image |
   | God rays | A strong light with something in front of it | High | light and image |
   | Live ambient occlusion | Many objects close together, high tier | High | light and image |
   | Water | Water in the scene | Medium to high | [water](references/water.md) |
   | Caustics | Clear shallow water over ground | Medium | water |
   | Planar reflection | Wet or polished flat floor; one per view | High | water |
   | Procedural models | Regular, built things | Low | [building and amount](references/building-and-amount.md) |
   | Instancing | The same shape about 20 times or more | Saves cost | building and amount |
   | Particles | Dust, sparks, rain, snow | Medium | building and amount |

6. **Keep the image order:** scene with ambient occlusion and fog → god rays → bloom → ACES → colour grading → anti-aliasing.
   Tone mapping happens once.
7. **Keep the page a page.** Taste decides layout, type, colour and copy around the canvas. Glow, gradient and shadow belong to
   bright things inside the scene, never to HTML cards or buttons. Real photographs stay where the page needs them.
8. **Make it fast and safe.** Use [performance and fallback](references/performance-and-fallback.md) for the still picture, late
   loading, the three quality tiers, pausing, a lost graphics context and cleaning up. This is part of the job, not an extra.
9. **Look at it.** Open screenshots at 1440, 768 and 390 px. Turn each effect off once: if the picture does not get worse, leave
   it off. Then crop the main object, its lamp and its reflection at full size and fix what you see:
   - the reflection is dimmer than its source, in one piece, and starts where the object meets the water or floor;
   - no part pokes through another, and there are no holes or cut-off ends;
   - only the lamp itself glows, not the post that holds it; fog has no hard edge.
10. **Do not wait for a slow scene.** Give every browser check a 30-second limit; if a "before" picture does not come, go on
   without it and say so. The screenshot command is in performance and fallback, under "Measure".

For the three.js API itself load one skill at a time with `agylite skill load threejs/<name>`: `threejs-geometry`,
`threejs-lighting`, `threejs-textures`, `threejs-animation`, `threejs-loaders`, `threejs-interaction`, `threejs-performance`.

**When something looks wrong**

| You see | Look at |
|---|---|
| Black metal | No environment map |
| Flickering or striped shadows | Shadow camera too large, then `normalBias` |
| Grey, washed-out colours | Tone mapping or sRGB applied twice |
| Everything glows | Bloom threshold below 1 |
| Colours too pale on a textured object | Colour map without `SRGBColorSpace` |
| Works in Chrome, not on another device | Run with `forceWebGL: true` and read the console |

## Report

- The scene in one sentence, the effects used and the reason for each.
- Renderer and three.js version; whether WebGPU and WebGL 2 were both tested.
- Draw calls, download size and frame time, with the device they were measured on. Say what was not measured.

## Before you finish

- No errors or warnings in the console, on WebGPU and with `forceWebGL: true`.
- With 3D blocked, the page still shows the picture, the text and a working main button.
- With reduced motion the scene stands still; off screen or in a hidden tab it stops drawing.
- The page scrolls by wheel and by touch over the canvas, and everything clickable works from the keyboard.
- On a page you wrote: a price, date or time that appears twice is the same, and a "from" price is the lowest one listed.
- Leaving and returning to the page several times does not raise `renderer.info.memory`.
