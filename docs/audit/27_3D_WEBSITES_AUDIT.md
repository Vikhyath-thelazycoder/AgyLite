# 27 — 3D websites (3D-1 to 3D-5)

Date: 2026-12-25 · Decision: D-065 · Status: **13 three.js skills bundled and the guide written and routed (section 6)
and proved with one page (section 7), released as 2.6.0**.

The plan, the 18 techniques and the comparison of three upstreams are in `docs/plan/IMPLEMENTATION_PLAN.md`, section
"3D websites (3D)". This document records what was brought in and how it was checked.

## 1. Source

[CloudAI-X/threejs-skills](https://github.com/CloudAI-X/threejs-skills), pin `9dd1234`, MIT, 20 files: 18 skills, the
license and a README. The skills target three.js r188.

| Taken (13) | Left out (5) |
|---|---|
| fundamentals, geometry, materials, lighting, textures, animation, loaders, shaders, postprocessing, interaction, performance, react-three-fiber, asset-pipeline | physics, webxr, audio, exporters, labels: not part of the owner's list; still in the pinned repo if a later step needs them |

## 2. Checks

- **Scan** (`scan_upstream.py`): zero hits in every category (MCP, network, telemetry, background, browser, shell,
  secrets, home folder, self-update, LLM API). No hooks, scripts or installers.
- **Read in full:** the 13 skills. Nothing in them tries to steer the agent. The only addresses are pinned
  `three@0.188.0` files on jsDelivr.
- **Names against the real package:** 290 imports and `THREE.` names in the code samples were looked up in the
  three.js 0.188.0 npm package. All exist. This proves the names, not that the samples run or look right; 3D-2 runs the
  samples the guide uses.
- **Not checked:** the React Three Fiber, drei, gltf-transform and gltfjsx claims. Those packages were not opened.

## 3. Changes made while bundling

| Skill | Change | Why |
|---|---|---|
| All 13 | A note at the top: new projects use `WebGPURenderer`, existing `WebGLRenderer` projects keep it, pixel ratio at most 2, how to load a named skill | The samples start with `WebGLRenderer` and an uncapped pixel ratio; D-065 chose otherwise |
| fundamentals, geometry, interaction, asset-pipeline | Links to the five skills left out are removed | They would point at nothing |
| postprocessing | The advice to install `n8ao` is replaced by a warning | `n8ao` 2.1.2 needs `postprocessing`, and 6.39.6 of that accepts three.js below 0.188.0 only (npm, 2026-12-25) |
| asset-pipeline | Ask before the first `npx` run and before installing `ktx` | `npx` downloads and runs a package |

## 4. Left for the next steps

- **Size.** Ten of the 13 skills are above the 2,500-token target; the largest is lighting, about 3,700. No route leads
  with one of them: the guide always leads and names them, so they need no core or ceiling (section 6).
- **Gaps in the source:** subsurface scattering, planar reflection, caustics, fresnel and volumetric light. Closed by the
  guide (section 5).
- `design/three-d` has a card because bundled files need a capability. Its mode was `internal` until 3D-3.

## 5. The guide (3D-2)

`capabilities/design/three-d/GUIDE.md` (about 1,700 tokens) and five recipe files in `references/` cover all 18 techniques.

**Check:** `tools/three-d/check-samples.mjs` runs every JavaScript sample in Chromium, once on WebGPU and once on forced
WebGL 2. A sample passes with no console error or warning, a drawn canvas and, for scene samples, a visible change. Result on
three.js 0.188.0, 2026-12-25: 22 samples, 44 runs, 0 failed. The pictures were opened as well, because a pass says nothing
about the look.

**Found by running and looking, and corrected in the recipes:**

| Finding | What the guide does |
|---|---|
| The canvas was blank on WebGPU after the first picture: the resize observer fires later and clears it | The start code draws again after each resize |
| `bumpMap()` leaves noise made from a position flat; it only shifts texture coordinates | Own normal from four noise values |
| God rays keep 8 bits per channel and show bands in a dark sky | Buffer set to half float |
| God rays are only haze unless the light is in front of the camera and mostly blocked | Said in the recipe |
| `GTAONode` does not darken sunlit surfaces | Said in the recipe |
| `BatchedMesh` with 60 instances: 92 draw calls in the test scene on WebGPU, 7 on WebGL 2 | Said in the recipe |
| A bright `sunColor` turns `WaterMesh` brown | Dim value and a warning |

**Page behaviour, tried once:** with 3D blocked and after a lost WebGL context the picture comes back; reduced motion draws no
further frames; off screen the drawing stops and starts again; slowed frames step the tier from high to low; after cleaning up
every counter in `renderer.info.memory` is 0.

**Not checked:** a real WebGPU device loss (three.js ignores a deliberate `destroy()`; the handler is the same one WebGL uses),
React Three Fiber, real models and compressed textures, phones, frame rates. The tier numbers are still starting values. 3D-4
covers phones, frame rates and tiers.

## 6. The routes (3D-3)

- **`three-d`** leads work on a 3D scene with the guide. "3D" counts only in front of something a page can show, and effects
  such as bloom or water only together with "scene". Other 3D tools (video, CSS, game engines, printing) stay out unless the
  request names three.js, WebGL, WebGPU or React Three Fiber.
- **`three-d-page`** marks a new page. Taste then loads next to the guide and wins a disagreement about the page. The Taste core
  says that inside a 3D canvas the guide decides light, glow and shadow.
- **On a 3D landing page Elaya (landing copy) does not load**, because a prompt gets two whole skills at most.
- **Size of the skill text:** 4,116 tokens for "build a 3d website with three.js", ceiling 4,300. Scene work alone stays under
  the normal 2,500.
- **Checked** in `tests/routing/test_three_d.py`: 14 requests that must load the guide and 15 look-alikes that must not, each for
  a new and an existing project, and the text the hook really sends, on a bundle built from this checkout. The three.js skills
  the guide names all load by name there.
- **Known limit:** the rules match words. A request that means 3D without naming it ("make the bottle turn when I drag it")
  is not routed to the guide.

## 7. The proof page (3D-4)

`tools/three-d/harbour`: "Slackwater", an invented candle workshop, with a live night harbour as the first screen. Check it with
`node tools/three-d/check-page.mjs --three <three package> --playwright <folder> --out <dir>` (parts: pages, switches, behaviour,
speed). `tools/` is not part of the installed bundle.

**Result:** 21 switches cover the 18 techniques, and each one visibly changes the picture on both renderers. No console messages at
1440, 768 and 390 px. With 3D blocked, or without WebGPU and WebGL, the picture, text and button stay. Taste lint and inspect report
0 failures; `agylite verify --browser` passes.

**Milliseconds per frame**, each frame waited for, Apple laptop, page 1440 × 900 at pixel ratio 2:

| | High (82 draw calls) | Medium (56) | Low (27) |
|---|---|---|---|
| WebGPU | 18 | 5 | 4 |
| WebGL 2 | 26 | 19 | 11 |

three.js itself is 841 KB compressed from the CDN, which has no minified files.

**Wrong or missing in the guide, now corrected**

| Found | Correction |
|---|---|
| Stepping down a tier resized the shadow map in use: errors on both renderers | Size is set before the first frame only |
| `pipeline.dispose()` leaves the image passes: 29 textures stayed, and more with each tier change | Every pass is freed; 2 textures of three.js's own remain |
| Water plus reflection fails on WebGPU when ambient occlusion is off, which is the medium tier | `samples: renderer.samples` on the reflector |
| God rays gave only haze, and crash when nothing receives shadows | Tight shadow box, light from the side; both conditions named |
| Lamps break into yellow flakes in the wet stone | Coarse distortion and an average of five looks |
| WebGL 2 is clearly slower | It starts on medium |

One fresh critique gave eight findings. Fixed: booking links per date, flakes, cut-off windows, hard light shaft, text over the
bollard, a pause button, rain under the roof, flat candle tops and two slips in the copy. Not done: the dark crate fronts.

**Not measured:** a phone, and a minified download. For the phone, open the page with `?stats` over https; over plain `http://` it
can only use WebGL 2.

## 8. Scratch install (3D-5)

Commit `0373742` installed with `scripts/install` into an empty home folder. Bundle `948ed56f4029` built and intact; `agylite doctor`
63 passed, 0 failed, 5 warnings (old pins, two optional tools not installed). In an empty project there, "build a 3d website with
three.js" and "add bloom to my three.js scene" load the guide, "3D printing shop website" does not, and a three.js skill loads by
name.

The first attempt stopped while fetching Graphify from GitHub; the same command worked a minute later, and the installer went on from
where it had stopped. At that commit `agylite bundle fetch` did not retry and showed a Python traceback; 2.6.0
retries each download and shows git's own message.
