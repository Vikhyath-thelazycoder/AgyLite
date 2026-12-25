# Surfaces: materials, detail, rim light, noise, subsurface scattering

Every sample uses `scene`, `camera`, `renderer`, `sun` and `pipeline` from the start code in `GUIDE.md`. Cost words compare
the techniques with each other: low, medium, high.

## 1. PBR materials

**Use it for** every lit object. Metal is 0 or 1, never in between. Roughness carries the character of the material.
**Cost:** low. `MeshPhysicalNodeMaterial` (clearcoat, transmission, sheen) costs more; keep it for the main object.

```js
import * as THREE from 'three/webgpu';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;  // stand-in until the project has an HDR
scene.environmentIntensity = 0.4;
pmrem.dispose();

const lacquer = new THREE.MeshPhysicalNodeMaterial({ color: 0x7a1f12, roughness: 0.45, clearcoat: 1, clearcoatRoughness: 0.08 });
const brass = new THREE.MeshStandardNodeMaterial({ color: 0xc8963e, metalness: 1, roughness: 0.28 });
const bowl = new THREE.Mesh(new THREE.SphereGeometry(0.8, 64, 32), lacquer);
const ring = new THREE.Mesh(new THREE.TorusGeometry(0.95, 0.06, 24, 96), brass);
bowl.position.y = ring.position.y = 0.9;
bowl.castShadow = ring.castShadow = true;
scene.add(bowl, ring);
```

**Cheaper:** `MeshLambertNodeMaterial` for small or distant things.
**Usual mistake:** no environment map. Metal reflects its surroundings, so without one it is black.

## 2, 3 and 4. Normal, roughness and baked ambient occlusion maps

**Use them for** anything seen up close. One flat roughness on a large surface is what makes a scene look like plastic.
**Cost:** low; download size is the real price. Pack occlusion, roughness and metalness into one file (red, green, blue).

```js
import * as THREE from 'three/webgpu';

const loader = new THREE.TextureLoader();
const [color, normal, orm] = await Promise.all(
  ['/textures/stone_color.webp', '/textures/stone_normal.webp', '/textures/stone_orm.webp'].map((u) => loader.loadAsync(u)));
color.colorSpace = THREE.SRGBColorSpace;            // colour only: normal, roughness and occlusion are data
for (const t of [color, normal, orm]) {
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(3, 3);
  t.anisotropy = Math.min(8, renderer.getMaxAnisotropy());
}
const stone = new THREE.MeshStandardNodeMaterial({ map: color, normalMap: normal, aoMap: orm, roughnessMap: orm, roughness: 1 });
stone.normalScale.set(0.8, 0.8);
const wall = new THREE.Mesh(new THREE.BoxGeometry(3, 2, 0.3), stone);
wall.position.set(0, 1, -1);
wall.castShadow = wall.receiveShadow = true;
scene.add(wall);
```

Ambient occlusion on moving or procedural objects is `GTAONode` in the image pipeline (`light-and-image.md`, high tier).
**Cheaper:** drop the normal map on distant objects and keep the roughness map.
**Usual mistakes:** `SRGBColorSpace` on a data map; a DirectX normal map, which looks lit from below (use
`normalScale.y = -1`); expecting `aoMap` to darken direct light. It only affects light from the environment.

## 6. Fresnel rim light

**Use it to** separate a dark object from a dark background. Give it a direction, so it reads as light and not as a glow.
**Cost:** low.

```js
import * as THREE from 'three/webgpu';
import { color, normalView, normalWorld, positionViewDirection } from 'three/tsl';

const rim = normalView.dot(positionViewDirection).saturate().oneMinus().pow(3);
const fromAbove = normalWorld.y.mul(0.5).add(0.5);
const material = new THREE.MeshStandardNodeMaterial({ color: 0x14181d, roughness: 0.6 });
material.emissiveNode = color(0x8fb7d9).mul(rim).mul(fromAbove).mul(0.8);
const figure = new THREE.Mesh(new THREE.CapsuleGeometry(0.45, 1, 16, 48), material);
figure.position.y = 1;
figure.castShadow = true;
scene.add(figure);
```

**Cheaper:** nothing needed.
**Usual mistake:** a strong rim on every object. Use it on the subject only, and keep it under the bloom threshold.

## 9. Procedural noise

**Use it for** stone, wood, plaster, clouds and terrain without downloads, and to break up any flat value.
**Cost:** medium when computed per pixel (the normal below evaluates the noise four times), low once baked.

```js
import * as THREE from 'three/webgpu';
import { Fn, color, float, mix, mx_fractal_noise_float, normalLocal, positionLocal, transformNormalToView, vec3 } from 'three/tsl';

const height = Fn(([p]) => mx_fractal_noise_float(p.mul(2.5), 4));      // roughly -1 to 1
const grain = height(positionLocal);

// bumpMap() works with textures only: it shifts texture coordinates, so noise made from a position stays flat.
const bumpNormal = Fn(([p, strength]) => {
  const e = float(0.01);
  const h = height(p);
  const gradient = vec3(height(p.add(vec3(e, 0, 0))), height(p.add(vec3(0, e, 0))), height(p.add(vec3(0, 0, e)))).sub(h).div(e);
  const alongSurface = gradient.sub(normalLocal.mul(gradient.dot(normalLocal)));
  return transformNormalToView(normalLocal.sub(alongSurface.mul(strength)).normalize());
});

const rock = new THREE.MeshStandardNodeMaterial();
rock.colorNode = mix(color(0x2f3336), color(0x8a8578), grain.mul(0.5).add(0.5));
rock.roughnessNode = grain.mul(0.25).add(0.7);
rock.normalNode = bumpNormal(positionLocal, 0.12);
const boulder = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 24), rock);
boulder.position.y = 1;
boulder.castShadow = true;
scene.add(boulder);
```

**Cheaper:** noise that does not move belongs in a texture, drawn once:

```js
import * as THREE from 'three/webgpu';
import { mx_fractal_noise_float, texture, uv, vec4 } from 'three/tsl';

const bake = new THREE.NodeMaterial();
bake.fragmentNode = vec4(mx_fractal_noise_float(uv().mul(8), 5).mul(0.5).add(0.5).toVec3(), 1);
const baked = new THREE.RenderTarget(512, 512, {
  depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter,
});
const quad = new THREE.QuadMesh(bake);
renderer.setRenderTarget(baked);
quad.render(renderer);
renderer.setRenderTarget(null);
bake.dispose();

const plaster = new THREE.MeshStandardNodeMaterial({ color: 0xb8ab98 });
plaster.roughnessNode = texture(baked.texture).r.mul(0.5).add(0.45);
plaster.colorNode = texture(baked.texture).r.mul(0.5).add(0.5).mul(0.6);
const panel = new THREE.Mesh(new THREE.BoxGeometry(2, 2, 0.1), plaster);
panel.position.y = 1;
scene.add(panel);
```

**Usual mistakes:** noise from `positionWorld` on a moving object (the pattern slides over it); repeating the baked texture,
which shows seams because this noise does not tile.

## 18. Subsurface scattering

**Use it for** wax, skin, leaves, marble and thin cloth, with a light behind or inside the object. Without a back light it
does nothing visible.
**Cost:** medium. `MeshSSSNodeMaterial` is marked experimental in three.js 0.188. (`SSSNode` is something else:
screen-space shadows.)

```js
import * as THREE from 'three/webgpu';
import { color, float, positionLocal, smoothstep } from 'three/tsl';

const wax = new THREE.MeshSSSNodeMaterial({ color: 0xe8d3ae, roughness: 0.55 });
const thin = smoothstep(-0.6, 0.6, positionLocal.y);          // 1 = thin, light passes; use a thickness map for a model
wax.thicknessColorNode = color(0xff7a2e).mul(thin);
wax.thicknessDistortionNode = float(0.3);
wax.thicknessAmbientNode = float(0.15);
wax.thicknessAttenuationNode = float(0.5);
wax.thicknessPowerNode = float(3);
wax.thicknessScaleNode = float(4);

const candle = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.32, 1.2, 48), wax);
candle.position.y = 0.6;
candle.castShadow = true;
const flame = new THREE.PointLight(0xffa24d, 6, 6);
flame.position.set(0, 1.45, -0.5);                            // behind and above, seen through the wax
scene.add(candle, flame);
```

**Cheaper** (low tier, or if the experimental material breaks): light that wraps around the edge.

```js
import * as THREE from 'three/webgpu';
import { color, normalWorld, uniform } from 'three/tsl';

const toSun = uniform(sun.position.clone().sub(sun.target.position).normalize());   // update it if the sun moves
const facing = normalWorld.dot(toSun);
const wrapped = facing.add(0.6).div(1.6).saturate().sub(facing.saturate());        // only the band past the edge
const wax = new THREE.MeshStandardNodeMaterial({ color: 0xe8d3ae, roughness: 0.55 });
wax.emissiveNode = color(0xff7a2e).mul(wrapped).mul(0.5);
const candle = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.32, 1.2, 48), wax);
candle.position.y = 0.6;
scene.add(candle);
```

**Usual mistakes:** the same strength everywhere: thick parts stay dark, and that difference is the effect. A point light
closer than about 0.4 m to the wax: with bloom it gets a red halo.
