# Water: surface, caustics, reflection

Every sample uses `scene`, `camera`, `renderer`, `sun` and `pipeline` from the start code in `GUIDE.md`. Choose one:

| Scene | Use |
|---|---|
| Lake, sea or harbour seen from above the surface | `WaterMesh` (15a) |
| Shallow water, a pool, a shore: you see the ground | Own surface (15b) with caustics (16) |
| Wet stone, polished floor, still water | Planar reflection (17) |

`WaterMesh` already contains a planar reflection. Never add a second one to the same view.

## 15a. Open water

**Cost:** high, because the scene is drawn again for the reflection.

```js
import * as THREE from 'three/webgpu';
import { WaterMesh } from 'three/addons/objects/WaterMesh.js';

const ripples = await new THREE.TextureLoader().loadAsync('/textures/water_normal.webp');   // a tiling normal map
ripples.wrapS = ripples.wrapT = THREE.RepeatWrapping;
const water = new WaterMesh(new THREE.PlaneGeometry(200, 200), {
  waterNormals: ripples,
  sunDirection: sun.position.clone().normalize(),
  sunColor: 0x5a5044,                                         // also tints the whole surface: keep it dim
  waterColor: 0x06222b,
  distortionScale: 3,
  size: 6,                                                    // larger = smaller ripples
  resolutionScale: 0.5,
});
water.rotation.x = -Math.PI / 2;
water.position.y = 0.05;
scene.add(water);
```

**Cheaper:** `resolutionScale: 0.25`, or the own surface below, which reflects a colour and not the scene.
**Usual mistakes:** a bright `sunColor`, which turns the water to mud; a normal map loaded as `SRGBColorSpace`; `distortionScale` at its default of 20 on a small scene, which tears
the reflection apart.

## 15b. Shallow water with waves, depth colour and foam

**Cost:** medium. Water must be `transparent`, so that it is drawn after the ground whose depth it reads.

```js
import * as THREE from 'three/webgpu';
import { Fn, cameraFar, cameraNear, color, float, mix, mx_noise_float, normalView, perspectiveDepthToViewZ, positionGeometry,
  positionView, positionViewDirection, positionWorld, smoothstep, time, transformNormalToView, varying, vec2, vec3,
  viewportDepthTexture } from 'three/tsl';

const waves = [[1, 0.3, 1.7, 0.035, 1.1], [-0.4, 1, 2.9, 0.02, 1.6], [0.7, -0.8, 5.3, 0.008, 2.3]];   // x, y, frequency, height, speed
const surface = Fn(([p]) => {                                 // height, and the slope in x and y
  let sum = vec3(0);
  for (const [x, y, f, h, s] of waves) {
    const dir = new THREE.Vector2(x, y).normalize();
    const phase = p.dot(vec2(dir.x, dir.y)).mul(f).add(time.mul(s));
    sum = sum.add(vec3(phase.sin().mul(h), phase.cos().mul(h * f * dir.x), phase.cos().mul(h * f * dir.y)));
  }
  return sum;
});
const wave = surface(positionGeometry.xy);

const water = new THREE.MeshStandardNodeMaterial({ transparent: true, roughness: 0.08, metalness: 0 });
water.positionNode = positionGeometry.add(vec3(0, 0, wave.x));
water.normalNode = transformNormalToView(varying(vec3(wave.y.negate(), wave.z.negate(), 1)).normalize());

const groundZ = perspectiveDepthToViewZ(viewportDepthTexture().r, cameraNear, cameraFar);
const depth = positionView.z.sub(groundZ).max(0);             // metres of water along the view
const deep = smoothstep(0, 1.6, depth);
const fresnel = normalView.dot(positionViewDirection).saturate().oneMinus().pow(5).mul(0.9).add(0.04);
const foam = smoothstep(0.16, 0, depth.add(mx_noise_float(positionWorld.xz.mul(7).add(time.mul(0.3))).mul(0.08)));

water.colorNode = mix(mix(color(0x3f8f8a), color(0x06303a), deep), color(0xf2f5f3), foam);
water.emissiveNode = color(0x9fb8c6).mul(fresnel).mul(0.35);  // stands in for the sky; not needed with an environment map
water.opacityNode = mix(float(0.35), float(0.95), deep).max(foam).max(fresnel);

const sea = new THREE.Mesh(new THREE.PlaneGeometry(12, 12, 160, 160), water);
sea.rotation.x = -Math.PI / 2;
sea.position.y = 0.35;
scene.add(sea);
```

**Cheaper:** fewer segments, no foam, and `depth` replaced by a fixed number.
**Large water:** work out the wave normal per pixel, not in `varying()`; the grid is too coarse for it.
**Usual mistakes:** too few segments for the shortest wave, so it jumps; forgetting `transparent: true`: the water then loses
its depth colour and foam; an `OrthographicCamera`, which needs `orthographicDepthToViewZ`.

## 16. Caustics

**Use it with** water you can see through, on the ground below it. Never without water.
**Cost:** medium: two noise lookups per pixel of ground.

```js
import * as THREE from 'three/webgpu';
import { Fn, color, float, mx_worley_noise_float, positionWorld, smoothstep, time, vec2, vec3 } from 'three/tsl';

const level = float(0.35);                                    // height of the water surface
const net = Fn(([p, t]) => {
  const a = mx_worley_noise_float(vec3(p.mul(2.2), t));
  const b = mx_worley_noise_float(vec3(p.mul(2.9).add(vec2(5.2, 1.3)), t.mul(1.3)));
  return a.min(b).pow(2).mul(3);
});
const under = level.sub(positionWorld.y);
const mask = smoothstep(0, 0.08, under).mul(smoothstep(3, 0.4, under));      // starts at the surface, fades with depth
const sand = new THREE.MeshStandardNodeMaterial({ roughness: 0.95 });
sand.colorNode = color(0x8d7a5c).mul(net(positionWorld.xz, time.mul(0.5)).mul(mask).add(0.75));
const ground = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), sand);
ground.rotation.x = -Math.PI / 2;
ground.position.y = 0.02;
ground.receiveShadow = true;
scene.add(ground);
```

The pattern multiplies the ground colour, so shadows and dark places stay dark without extra work.
**Cheaper:** a tiling caustics texture sampled twice at different speeds, combined with `min`.
**Usual mistake:** adding the pattern as emissive light: it then shines in the shadow and at night.

## 17. Planar reflection

**Use it for** one flat surface that shows the scene: a wet street, polished stone, still water.
**Cost:** high: the visible scene is drawn a second time. At most one per view.

```js
import * as THREE from 'three/webgpu';
import { color, mx_fractal_noise_float, mx_noise_vec3, normalWorldGeometry, cameraPosition, positionWorld, reflector, smoothstep } from 'three/tsl';

const mirror = reflector({ resolutionScale: 0.5, bounces: false, samples: renderer.samples });    // samples: see below
mirror.uvNode = mirror.uvNode.add(mx_noise_vec3(positionWorld.xz.mul(9)).xy.mul(0.006));      // rough stone bends it
const puddle = smoothstep(-0.15, 0.25, mx_fractal_noise_float(positionWorld.xz.mul(0.9), 3));
const toEye = cameraPosition.sub(positionWorld).normalize();
const fresnel = normalWorldGeometry.dot(toEye).saturate().oneMinus().pow(3).mul(0.8).add(0.12);

const wet = new THREE.MeshStandardNodeMaterial();
wet.colorNode = color(0x3a3d40).mul(puddle.mul(-0.6).add(1));                                // wet stone is darker
wet.roughnessNode = puddle.mul(-0.7).add(0.85);                                              // and smoother
wet.emissiveNode = mirror.rgb.mul(puddle).mul(fresnel);
const street = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), wet);
street.rotation.x = -Math.PI / 2;
street.position.y = 0.01;
street.receiveShadow = true;
street.add(mirror.target);                                    // the mirror plane faces the target's +Z, like the plane
scene.add(street);

const post = new THREE.Mesh(new THREE.BoxGeometry(0.4, 1.8, 0.4), new THREE.MeshStandardNodeMaterial({ color: 0xb5532d }));
post.position.set(0.3, 0.9, -0.4);
post.castShadow = true;
scene.add(post);
```

**Cheaper:** `resolutionScale: 0.25`; or no reflector, low roughness and an environment map.
**With the water of 15b in the same scene**, leave `samples` in. Without it WebGPU reports "Binding multisampled flag doesn't
match", because the water reads the depth of two images with different anti-aliasing.
**Lamps in the reflection** break into bright flakes when the distortion is fine and strong. Keep it coarse and small, and
average a few looks up and down: `mirror.sample(mirror.uvNode.add(vec2(0, i * 0.018))).rgb.min(0.5)` for i from -2 to 2.
**A reflection brighter than its lamp:** bloom is counting it as a lamp too. Keep the reflected colour under the bloom
threshold; the `.min(0.5)` above does that.
**Usual mistakes:** forgetting to add `mirror.target`, so the reflection comes from the wrong plane; using it for a curved
surface; a perfect mirror where the material should be wet stone.
