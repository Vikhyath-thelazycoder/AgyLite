# Light and image: shadows, glow, fog, tone, grading

Every sample uses `scene`, `camera`, `renderer`, `sun` and `pipeline` from the start code in `GUIDE.md`.

## 5. Soft directional shadows

**Use it for** the one main light. Objects without a contact shadow float.
**Cost:** medium: every shadow light draws the scene again, a point light six times.

```js
import * as THREE from 'three/webgpu';

renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;      // PCFSoftShadowMap was removed
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.radius = 4;                             // softness, in shadow map pixels
sun.shadow.bias = -0.0005;
sun.shadow.normalBias = 0.02;
const box = sun.shadow.camera;                     // tight around what is visible: this decides the sharpness
box.left = box.bottom = -4;
box.right = box.top = 4;
box.near = 1;
box.far = 20;
box.updateProjectionMatrix();

const post = new THREE.Mesh(new THREE.BoxGeometry(0.4, 2, 0.4), new THREE.MeshStandardNodeMaterial({ color: 0x9a8f80 }));
post.position.y = 1;
post.castShadow = post.receiveShadow = true;
scene.add(post);
```

**Cheaper:** a 1024 or 512 map; when nothing moves, `sun.shadow.autoUpdate = false` and `sun.shadow.needsUpdate = true`
after each change. `VSMShadowMap` is softer, but light leaks where shadows overlap and every receiver also casts.
**Usual mistakes:** a shadow camera as big as the world (blocky, flickering shadows); fixing stripes with a large `bias`, which
lifts the shadow off the object. Tighten the box first, then raise `normalBias`.

## 13a. Emissive light

**Use it for** lamps, screens and embers. Emissive makes a surface bright; it does not light anything else, so add a real
light where the surroundings must be lit.
**Cost:** low, plus the light.

```js
import * as THREE from 'three/webgpu';

const glass = new THREE.MeshStandardNodeMaterial({ color: 0x000000, emissive: 0xffa447, emissiveIntensity: 4 });
const lantern = new THREE.Mesh(new THREE.SphereGeometry(0.18, 32, 16), glass);
lantern.position.set(-0.8, 1.2, 0.4);
const light = new THREE.PointLight(0xffa447, 5, 5);     // short range, no shadow
lantern.add(light);
scene.add(lantern);
```

**Cheaper:** no light for lamps in the distance; the emissive surface and bloom are enough.
**Usual mistake:** a point light with a shadow in every lamp.

## 14a. Volumetric fog

**Use it for** depth and scale. Fog lying low over ground or water costs almost nothing.
**Cost:** low. Light shafts are the expensive part (14b).

```js
import * as THREE from 'three/webgpu';
import { color, exponentialHeightFogFactor, float, fog, mx_noise_float, positionWorld, time, vec3 } from 'three/tsl';

const tint = color(0x1b2733);
const drift = mx_noise_float(positionWorld.mul(0.6).add(vec3(time.mul(0.08), 0, 0))).mul(0.35).add(1);
scene.fogNode = fog(tint, exponentialHeightFogFactor(float(0.12).mul(drift), float(1.6)));   // density, top of the fog
scene.backgroundNode = tint;                                  // same colour, or the horizon shows a hard line
```

**Cheaper:** `scene.fog = new THREE.FogExp2(0x1b2733, 0.05)`.
**Usual mistakes:** fog and background in different colours; grey fog over a coloured scene; expecting the fog to catch
light. It only fades to a colour.

## 4b, 7, 8, 13b and 14b. The image pipeline

One pipeline builds the image, in this order: scene with ambient occlusion and fog → light shafts → bloom → ACES → colour
grading → anti-aliasing. Bloom needs the bright values from before tone mapping; grading needs the colours after it.

**Use it as is** and switch parts off by tier. **Cost:** ACES and grading low, bloom medium, ambient occlusion and light
shafts high.

```js
import * as THREE from 'three/webgpu';
import { builtinAOContext, color, mrt, normalView, pass, renderOutput, screenUV, texture3D } from 'three/tsl';
import { ao } from 'three/addons/tsl/display/GTAONode.js';
import { bilateralBlur } from 'three/addons/tsl/display/BilateralBlurNode.js';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';
import { depthAwareBlend } from 'three/addons/tsl/display/depthAwareBlend.js';
import { fxaa } from 'three/addons/tsl/display/FXAANode.js';
import { godrays } from 'three/addons/tsl/display/GodraysNode.js';
import { lut3D } from 'three/addons/tsl/display/Lut3DNode.js';

// A small colour cube made in code. For a designer's .cube file use LUTCubeLoader instead.
function gradeCube(shadows, highlights, amount = 0.12, size = 16) {
  const data = new Uint8Array(size ** 3 * 4);
  const dark = new THREE.Color(shadows), bright = new THREE.Color(highlights);
  for (let i = 0; i < size ** 3; i++) {
    const rgb = [i % size, Math.floor(i / size) % size, Math.floor(i / size ** 2)].map((v) => v / (size - 1));
    const light = rgb[0] * 0.2126 + rgb[1] * 0.7152 + rgb[2] * 0.0722;
    ['r', 'g', 'b'].forEach((c, k) => {
      const tint = dark[c] * (1 - light) + bright[c] * light;
      const mean = (dark.r + dark.g + dark.b) / 3 * (1 - light) + (bright.r + bright.g + bright.b) / 3 * light;
      data[i * 4 + k] = Math.round(255 * Math.min(1, Math.max(0, rgb[k] + (tint - mean) * amount * 4 * light * (1 - light) * 2)));
    });
    data[i * 4 + 3] = 255;
  }
  const cube = new THREE.Data3DTexture(data, size, size, size);
  cube.minFilter = cube.magFilter = THREE.LinearFilter;
  cube.needsUpdate = true;
  return cube;
}

const freeImage = () => pipeline.outputNode.traverse((node) => node.dispose());   // pipeline.dispose() leaves the passes behind

function buildImage({ occlusion, rays, glow }) {
  freeImage();                                                // or every tier change keeps the old render targets
  const scenePass = pass(scene, camera);
  if (occlusion) {
    const before = pass(scene, camera, { samples: 0 });       // depth and normals first
    before.transparent = false;
    before.setMRT(mrt({ output: normalView }));
    const shade = ao(before.getTextureNode('depth'), before.getTextureNode(), camera);
    shade.resolutionScale = 0.5;
    shade.radius.value = 0.4;
    scenePass.contextNode = builtinAOContext(shade.getTextureNode().sample(screenUV).r);
  }
  let image = scenePass.getTextureNode();
  if (rays) {                                                 // needs sun.castShadow and objects that cast shadows
    const depth = scenePass.getTextureNode('depth');
    const shafts = godrays(depth, camera, sun);
    shafts.getTextureNode().value.type = THREE.HalfFloatType;  // the default 8 bits show bands in a dark sky
    shafts.density.value = 1.5;
    shafts.maxDensity.value = 0.5;
    shafts.distanceAttenuation.value = 1;
    image = depthAwareBlend(image, bilateralBlur(shafts.getTextureNode()).getTextureNode(), depth, camera, { blendColor: color(0xbfd4e6) });
  }
  if (glow) image = image.add(bloom(image, 0.35, 0.5, 1));    // strength, radius, threshold: only values above 1 glow
  const toned = renderOutput(image);                          // renderer.toneMapping and sRGB, applied here and only here
  const graded = lut3D(toned, texture3D(gradeCube(0x1d3b53, 0xffd9a0)), 16, 1);
  pipeline.outputColorTransform = false;                      // because renderOutput() already did it
  pipeline.outputNode = fxaa(graded);
  pipeline.needsUpdate = true;
}

renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
buildImage({ occlusion: true, rays: true, glow: true });      // the tier decides
```

**Cheaper:** all three `false`. Rebuild with `buildImage` when the tier drops. FXAA can go when the renderer was made with
`antialias: true` and the grading is gentle.
**Usual mistakes**

- Tone mapping twice: grey, washed-out colours. If `renderOutput()` is used, `outputColorTransform` must be `false`.
- A bloom threshold of 0: the whole image glows. Raise `emissiveIntensity` on the lamp instead of the bloom strength.
- Grading before tone mapping: the colour cube only covers 0 to 1, so highlights clip.
- God rays that are only an even haze. They are drawn inside the sun's shadow camera and nowhere else, so fit its `left`,
  `right`, `top` and `bottom` tightly around the thing that blocks the light. Best is a light that crosses the view from the
  side and in front, through a few wide gaps; many narrow slats blur together. Then raise `density` (6 in a box
  6 m wide) and lower `maxDensity` (0.34) until no hard-edged wedge stands in the open sky.
- God rays that crash with "reading 'depthTexture'": the shadow map does not exist yet. `castShadow` on the sun and at least
  one object with `receiveShadow = true` are both needed.
- Expecting `GTAONode` to darken sunlit surfaces: it works on light from the environment, so it shows in shade and in gaps.
- The npm packages `postprocessing` and `n8ao`: they do not fit three.js 0.188.
