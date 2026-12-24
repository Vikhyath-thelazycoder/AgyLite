# 27 — 3D websites (3D-1)

Date: 2026-12-25 · Decision: D-065 · Status: **13 three.js skills bundled, unreleased**. No route loads them yet; the
guide (3D-2) and the routes (3D-3) come next.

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

- **Size.** Ten of the 13 skills are above the 2,500-token target; the largest is lighting, about 3,700. 3D-3 needs a
  short core or a measured ceiling for each one a route can lead with.
- **Gaps in the source:** subsurface scattering, planar reflection, caustics, fresnel and volumetric light. The guide
  writes those recipes (3D-2).
- `design/three-d` has a card because bundled files need a capability. Its mode is `internal`, so no request is routed
  to it before the guide exists.
