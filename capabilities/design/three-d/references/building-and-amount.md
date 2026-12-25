# Building and amount: procedural models, instancing, particles

Every sample uses `scene`, `camera`, `renderer`, `sun` and `pipeline` from the start code in `GUIDE.md`.

## 10. Procedural modelling

**Use it for** buildings, stones, trees, fences and anything regular. Use a real model for faces, hands and products.
**Cost:** low when merged into one geometry per material.

```js
import * as THREE from 'three/webgpu';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

function seeded(seed) {                                       // same seed, same scene, on every visit
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function pier(random, planks) {
  const parts = [];
  for (let i = 0; i < planks; i++) {
    const plank = new THREE.BoxGeometry(1.6 + random() * 0.15, 0.06, 0.22);
    plank.rotateY((random() - 0.5) * 0.04);
    plank.translate((random() - 0.5) * 0.06, 0.5 + random() * 0.015, i * 0.25 - planks * 0.125);
    parts.push(plank);
    if (i % 4 === 0) for (const side of [-0.7, 0.7]) {
      const leg = new THREE.CylinderGeometry(0.06, 0.07, 1, 10);
      leg.translate(side, 0, i * 0.25 - planks * 0.125);
      parts.push(leg);
    }
  }
  const merged = mergeGeometries(parts);
  parts.forEach((p) => p.dispose());
  return merged;
}

const wood = new THREE.MeshStandardNodeMaterial({ color: 0x6b5138, roughness: 0.85 });
const mesh = new THREE.Mesh(pier(seeded(7), 14), wood);
mesh.castShadow = mesh.receiveShadow = true;
scene.add(mesh);
```

**Cheaper:** `THREE.LOD` with a simple version beyond the distance where the difference is visible.
**Usual mistakes:** one mesh per plank; `Math.random()`, which changes the composition on every visit; perfectly even parts.
Merging needs the same attributes in every part.

## 11. Instancing

**Use it for** the same shape more than about 20 times: lamps, stones, grass, windows.
**Cost:** saves cost: one draw call for all of them.

```js
import * as THREE from 'three/webgpu';

const count = 400;
const stones = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.1, 1), new THREE.MeshStandardNodeMaterial({ roughness: 0.9 }), count);
const place = new THREE.Object3D(), tone = new THREE.Color();
for (let i = 0; i < count; i++) {
  const angle = i * 2.39996, distance = 0.16 * Math.sqrt(i);   // even spread without a grid
  place.position.set(Math.cos(angle) * distance, 0.05, Math.sin(angle) * distance);
  place.rotation.set(i, i * 1.7, 0);
  place.scale.setScalar(0.5 + ((i * 7919) % 100) / 100);
  place.updateMatrix();
  stones.setMatrixAt(i, place.matrix);
  stones.setColorAt(i, tone.setHSL(0.09, 0.12, 0.25 + ((i * 104729) % 100) / 400));
}
stones.castShadow = stones.receiveShadow = true;
stones.computeBoundingSphere();                               // again after moving instances, or they vanish at the edge
scene.add(stones);
```

Several shapes with one material: `BatchedMesh`. It saves work in JavaScript and, on WebGL 2, draw calls. On WebGPU three.js
0.188 still issues one draw per visible instance, so use an `InstancedMesh` per shape when draw calls are the problem.

```js
import * as THREE from 'three/webgpu';

const shapes = [new THREE.BoxGeometry(0.3, 0.3, 0.3), new THREE.ConeGeometry(0.2, 0.5, 12), new THREE.SphereGeometry(0.2, 16, 12)];
const vertices = shapes.reduce((n, g) => n + g.attributes.position.count, 0);
const indices = shapes.reduce((n, g) => n + g.index.count, 0);
const crates = new THREE.BatchedMesh(60, vertices, indices, new THREE.MeshStandardNodeMaterial({ color: 0x8c6f4e }));
const ids = shapes.map((g) => crates.addGeometry(g));
const at = new THREE.Matrix4();
for (let i = 0; i < 60; i++) {
  const instance = crates.addInstance(ids[i % ids.length]);
  crates.setMatrixAt(instance, at.makeTranslation((i % 10) * 0.45 - 2, 0.25, Math.floor(i / 10) * 0.45 - 1.5));
}
crates.castShadow = true;
scene.add(crates);
```

**Usual mistakes:** changing a matrix without `instanceMatrix.needsUpdate = true`; instancing objects that need separate
materials or clicks without reading `instanceId` from the raycaster.

## 12. Particles

**Use it for** dust, sparks, rain, snow and embers that the scene explains. Movement is calculated in the shader, so
JavaScript does nothing per frame.
**Cost:** medium. The price is overlap: a few thousand small particles are cheap, fifty large ones in front of the camera
are not.

```js
import * as THREE from 'three/webgpu';
import { color, hash, instanceIndex, mix, sin, smoothstep, time, uv, vec3 } from 'three/tsl';

const count = 600;
const a = hash(instanceIndex), b = hash(instanceIndex.add(1000)), c = hash(instanceIndex.add(2000));
const life = time.mul(a.mul(0.12).add(0.08)).add(b).fract();              // 0 to 1, then again from the start
const ember = new THREE.SpriteNodeMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
ember.positionNode = vec3(
  a.sub(0.5).mul(3).add(sin(time.mul(0.7).add(b.mul(6.28))).mul(0.2)),
  life.mul(2.6),
  c.sub(0.5).mul(3));
ember.scaleNode = b.mul(0.025).add(0.012);
const dot = smoothstep(0.5, 0.1, uv().sub(0.5).length());
const fade = smoothstep(0, 0.1, life).mul(smoothstep(1, 0.6, life));      // never pop in or out
ember.colorNode = mix(color(0xff5a1f), color(0xffc46b), c).mul(2);
ember.opacityNode = dot.mul(fade);

const embers = new THREE.Sprite(ember);
embers.count = count;
embers.frustumCulled = false;                                 // the bounds do not know about the shader movement
scene.add(embers);
```

**Cheaper:** a lower `embers.count`. Particles that must react to each other or to the pointer need a compute shader; test
that one on WebGL 2 as well, or leave it to WebGPU.
**Usual mistakes:** `Points` with a size above 1, which WebGPU draws as single pixels; additive blending on a bright
background, where it disappears; particles as decoration on a page that has no reason for them.
