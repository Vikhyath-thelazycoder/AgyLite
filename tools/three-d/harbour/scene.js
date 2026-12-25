// The night harbour, built from capabilities/design/three-d. Scene in one sentence: a wet stone quay after drizzle, late
// evening, a tray of wax candles in front, a low moon behind a slatted net loft.
// `off` holds the names of techniques to leave out, so each one can be compared (see TECHNIQUES).
import * as THREE from 'three/webgpu';
import {
  Fn, builtinAOContext, cameraFar, cameraNear, cameraPosition, color, exponentialHeightFogFactor, float, floor, fog, fract, hash,
  instanceIndex, mix, mrt, mx_fractal_noise_float, mx_noise_float, mx_noise_vec3, mx_worley_noise_float, normalLocal, normalView,
  normalWorld, normalWorldGeometry, pass, perspectiveDepthToViewZ, positionGeometry, positionLocal, positionView,
  positionViewDirection, positionWorld, positionWorldDirection, reflector, renderOutput, screenUV, sin, smoothstep, texture,
  texture3D, transformNormalToView, uniform, uv, vec2, vec3, vec4, viewportDepthTexture,
} from 'three/tsl';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { ao } from 'three/addons/tsl/display/GTAONode.js';
import { bilateralBlur } from 'three/addons/tsl/display/BilateralBlurNode.js';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';
import { depthAwareBlend } from 'three/addons/tsl/display/depthAwareBlend.js';
import { fxaa } from 'three/addons/tsl/display/FXAANode.js';
import { godrays } from 'three/addons/tsl/display/GodraysNode.js';
import { lut3D } from 'three/addons/tsl/display/Lut3DNode.js';

export const TECHNIQUES = ['pbr', 'normal', 'roughness', 'aomap', 'gtao', 'shadows', 'rim', 'aces', 'grade', 'noise', 'models',
  'instances', 'particles', 'emissive', 'bloom', 'fog', 'rays', 'water', 'caustics', 'reflection', 'sss'];

const SLIP = Math.atan(0.1);
const NIGHT = 0x142633, WARM = 0xffa447, WATER = -0.38, EDGE = -1.35;       // height of the water, left edge of the quay
const TIERS = {
  low: { pixelRatio: 1, shadow: 512, drops: 250 },
  medium: { pixelRatio: 1.5, shadow: 1024, drops: 600 },
  high: { pixelRatio: 2, shadow: 2048, drops: 1000 },
};

function seeded(seed) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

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

// ---------- shapes ----------

const box = (w, h, d, x, y, z, turn = 0) => new THREE.BoxGeometry(w, h, d).rotateY(turn).translate(x, y, z);
const tube = (top, bottom, h, x, y, z, sides = 12) => new THREE.CylinderGeometry(top, bottom, h, sides).translate(x, y, z);
const merged = (parts) => {
  const one = mergeGeometries(parts);
  parts.forEach((p) => p.dispose());
  return one;
};
const beam = (from, to, thick) => {
  const a = new THREE.Vector3(...from), b = new THREE.Vector3(...to), g = new THREE.BoxGeometry(thick, a.distanceTo(b), thick);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize()));
  return g.translate(...a.add(b).multiplyScalar(0.5));
};

// The net loft: open below, slatted above so that nets dry in the wind. The gaps make the shafts of
// moonlight.
function loft(random) {
  const parts = [], [x0, x1, z0, z1] = [1.5, 5.7, -3.6, -0.9];
  for (const x of [x0, (x0 + x1) / 2, x1]) for (const z of [z0, z1]) parts.push(box(0.16, 3.3, 0.16, x, 1.65, z));
  for (const z of [z0, z1]) parts.push(box(x1 - x0 + 0.3, 0.16, 0.14, (x0 + x1) / 2, 1.95, z), box(x1 - x0 + 0.3, 0.14, 0.14, (x0 + x1) / 2, 3.3, z));
  for (let i = 0, x = x0 + 0.17; x < x1 - 0.1; i++, x += 0.262) {
    const w = 0.24 + random() * 0.012;                         // few clear gaps: many narrow ones blur into an even haze
    if (i % 4 !== 2) parts.push(box(w, 3.2, 0.03, x, 1.62, z0));
    if (i % 5 !== 2) parts.push(box(w, 1.3, 0.03, x, 2.62, z1, (random() - 0.5) * 0.04));
  }
  for (let i = 0, z = z0 + 0.17; z < z1 - 0.1; i++, z += 0.262) if (i % 3 !== 1) parts.push(box(0.03, 3.2, 0.25, x1, 1.62, z));
  for (let i = 0, z = z1 + 0.1; z < 4; i++, z += 0.262) if (i % 5 !== 3) parts.push(box(0.03, 5.4, 0.262, x1 + 0.7, 2.7, z));   // the neighbour's fence, out of view
  for (const x of [x0, (x0 + x1) / 2, x1]) {
    parts.push(beam([x, 3.3, z0], [x, 4.3, (z0 + z1) / 2], 0.1), beam([x, 3.3, z1], [x, 4.3, (z0 + z1) / 2], 0.1));
    parts.push(beam([x, 1.4, z1], [x + 0.5, 1.95, z1], 0.08));
  }
  const slope = Math.atan2(1, (z1 - z0) / 2), long = Math.hypot(1, (z1 - z0) / 2) + 0.35;
  for (const side of [1, -1]) for (let i = 0; i < 9; i++) {
    const g = new THREE.BoxGeometry(x1 - x0 + 0.7, 0.03, long / 9 + 0.05).translate(0, 0.05 + (i % 2) * 0.012, (i + 0.5) * long / 9);
    parts.push(g.rotateX(slope).rotateY(side > 0 ? 0 : Math.PI).translate((x0 + x1) / 2, 4.3, (z0 + z1) / 2));
  }
  return merged(parts);
}

function pier(random) {
  const parts = [];
  for (let i = 0; i < 34; i++) {
    parts.push(box(0.24, 0.06, 1.3 + random() * 0.12, -3 - i * 0.26, -0.02 + random() * 0.015, -8 + (random() - 0.5) * 0.05, (random() - 0.5) * 0.04));
    if (i % 5 === 0) for (const side of [-0.6, 0.6]) parts.push(tube(0.07, 0.08, 2.4, -3 - i * 0.26, -0.7, -8 + side, 8));
  }
  return merged(parts);
}

function crate(size, x, y, z, turn) {
  const parts = [], t = 0.025, s = size / 2;
  for (let i = 0; i < 4; i++) {
    const h = -s + (i + 0.5) * size / 4;
    parts.push(new THREE.BoxGeometry(size, size / 4 - 0.02, t).translate(0, h, s), new THREE.BoxGeometry(size, size / 4 - 0.02, t).translate(0, h, -s),
      new THREE.BoxGeometry(t, size / 4 - 0.02, size).translate(s, h, 0), new THREE.BoxGeometry(t, size / 4 - 0.02, size).translate(-s, h, 0),
      new THREE.BoxGeometry(size, t, size / 4 - 0.012).translate(0, s - 0.01, h));
  }
  for (const a of [-1, 1]) for (const b of [-1, 1]) parts.push(new THREE.BoxGeometry(0.05, size, 0.05).translate(a * (s + 0.01), 0, b * (s + 0.01)));
  parts.push(new THREE.BoxGeometry(size - 0.05, size - 0.05, size - 0.05));
  return merged(parts).rotateY(turn).translate(x, y + s, z);
}

const barrel = (x, z, r = 0.27, h = 0.8) => new THREE.LatheGeometry(
  [[0, 0], [r * 0.82, 0], [r * 0.95, h * 0.2], [r, h * 0.5], [r * 0.95, h * 0.8], [r * 0.82, h], [r * 0.74, h], [r * 0.74, h - 0.04], [0, h - 0.04]]
    .map(([a, b]) => new THREE.Vector2(a, b)), 24).translate(x, 0, z);

function hull() {
  const [long, wide] = [40, 14], position = [], uvs = [], index = [];
  for (let i = 0; i <= long; i++) for (let k = 0; k <= wide; k++) {
    const u = i / long * 2 - 1, v = k / wide * 2 - 1, taper = Math.max(0.02, 1 - Math.abs(u) ** (u > 0 ? 2.2 : 4) * (u > 0 ? 1 : 0.35));
    position.push(u * 1.7, 0.62 * Math.abs(v) ** 2.1 * (0.85 + 0.15 * taper) - 0.12 + 0.2 * u * u, v * 0.68 * taper);
    uvs.push(i / long, k / wide);
    if (i < long && k < wide) {
      const a = i * (wide + 1) + k, b = a + wide + 1;
      index.push(a, a + 1, b, b, a + 1, b + 1);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(position, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
  g.setIndex(index);
  g.computeVertexNormals();
  return g;
}

function town(random) {
  const walls = [], windows = [];
  for (let row = 0; row < 4; row++) for (let i = 0; i < 17; i++) {
    const w = 2.1 + random() * 1.2, h = 2.4 + random() * 1.8, x = -27 + i * 3.3 + random() + row, z = -34 - row * 4.2, y = row * 2.3 - 0.2 + random() * 0.7;
    walls.push(box(w, h, 3, x, y + h / 2, z).toNonIndexed());
    const roof = new THREE.ExtrudeGeometry(new THREE.Shape([[-w / 2 - 0.1, 0], [w / 2 + 0.1, 0], [0, 1 + random() * 0.5]].map((p) => new THREE.Vector2(...p))), { depth: 3.2, bevelEnabled: false });
    walls.push(roof.translate(x, y + h, z - 1.6), box(0.35, 0.9, 0.35, x + w * 0.3, y + h + 0.8, z).toNonIndexed());
    for (let a = 0; a < 2; a++) for (let b = row ? 1 : 0; b < 2; b++) if (random() < 0.5) windows.push([x + (a - 0.5) * w * 0.5, y + 0.6 + b * (h - 1.3), z + 1.52, random()]);
  }
  walls.push(box(64, 1.6, 2, 0, -0.5, -31.5).toNonIndexed());
  return { walls: merged(walls), windows };
}

// ---------- the scene ----------

export async function start(canvas, { off = new Set(), tier = 'high', forceWebGL = false } = {}) {
  const on = (name) => !off.has(name);
  const renderer = new THREE.WebGPURenderer({ canvas, antialias: true, forceWebGL });
  await renderer.init();
  renderer.shadowMap.enabled = on('shadows') || on('rays');
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = on('aces') ? THREE.ACESFilmicToneMapping : THREE.LinearToneMapping;
  renderer.toneMappingExposure = 1.15;

  const clock = uniform(0), lit = uniform(1);                  // own clock: it stands still when the scene is paused
  const random = seeded(11);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 120);

  const pmrem = new THREE.PMREMGenerator(renderer);
  const room = new RoomEnvironment();
  if (on('pbr')) scene.environment = pmrem.fromScene(room, 0.04).texture;
  scene.environmentIntensity = 0.1;
  room.dispose();
  pmrem.dispose();

  const moonFrom = new THREE.Vector3(14, 8, -9).normalize();
  const sun = new THREE.DirectionalLight(0xa9c8e8, 3.2);
  sun.position.copy(moonFrom).multiplyScalar(16);
  sun.target.position.set(2.2, 0, 0);
  sun.position.add(sun.target.position);
  sun.castShadow = renderer.shadowMap.enabled;
  Object.assign(sun.shadow.camera, { left: -2.4, right: 3.6, bottom: -2.3, top: 2.6, near: 7, far: 23 });
  sun.shadow.radius = 4;
  sun.shadow.bias = -0.0005;
  sun.shadow.normalBias = 0.02;
  sun.shadow.autoUpdate = false;                               // what casts it never moves
  scene.add(sun, sun.target, new THREE.HemisphereLight(0x6f93b3, 0x1a1712, 0.5));

  // materials
  const solid = (options) => on('pbr') ? new THREE.MeshStandardNodeMaterial(options)
    : new THREE.MeshLambertNodeMaterial({ color: options.color });
  const height = Fn(([p]) => mx_fractal_noise_float(p, 4));
  const bump = Fn(([p, strength]) => {
    const e = float(0.01), h = height(p);
    const gradient = vec3(height(p.add(vec3(e, 0, 0))), height(p.add(vec3(0, e, 0))), height(p.add(vec3(0, 0, e)))).sub(h).div(e);
    const along = gradient.sub(normalLocal.mul(gradient.dot(normalLocal)));
    return transformNormalToView(normalLocal.sub(along.mul(strength)).normalize());
  });
  const wood = solid({ color: 0x4a3a2c, roughness: 0.75 });
  const rock = solid({ color: 0x4b4f52, roughness: 0.85 });
  const iron = solid({ color: 0x1a1d20, roughness: 0.42, metalness: 0.9 });
  if (on('noise')) {
    const grain = height(positionLocal.mul(vec3(5, 1.6, 5)));
    wood.colorNode = mix(color(0x2a2019), color(0x6d5641), grain.mul(0.5).add(0.5));
    wood.roughnessNode = grain.mul(0.25).add(0.6);
    const rough = height(positionLocal.mul(2.4));
    rock.colorNode = mix(color(0x24282b), color(0x7b776c), rough.mul(0.6).add(0.5));
    rock.roughnessNode = rough.mul(0.3).add(0.6);
    rock.normalNode = bump(positionLocal.mul(2.4), 0.09);
  }

  const add = (geometry, material, { casts = true, parent = scene } = {}) => {
    const mesh = new THREE.Mesh(geometry, material);
    mesh.castShadow = casts;
    mesh.receiveShadow = on('shadows');
    parent.add(mesh);
    return mesh;
  };

  // the quay: slabs drawn once into two textures, then used like downloaded maps
  const SIZE = 12;
  const slab = Fn(([p]) => {                                   // height, distance to the joint, tone of the slab
    const row = floor(p.y.div(0.74));
    const x = p.x.add(hash(row.add(3)).mul(1.3)).div(1.3);
    const cell = floor(x), f = vec2(fract(x).mul(1.3), fract(p.y.div(0.74)).mul(0.74));
    const joint = f.x.min(float(1.3).sub(f.x)).min(f.y).min(float(0.74).sub(f.y));
    const tone = hash(row.mul(57).add(cell).add(900));
    const wear = mx_fractal_noise_float(p.mul(3.1), 5);
    return vec3(smoothstep(0, 0.045, joint).mul(0.03).add(wear.mul(0.012)).add(tone.mul(0.01)), joint, tone);
  });
  const bake = (node) => {
    const target = new THREE.RenderTarget(2048, 2048, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
    target.texture.anisotropy = Math.min(8, renderer.getMaxAnisotropy());
    const material = new THREE.NodeMaterial();
    material.fragmentNode = node;
    renderer.setRenderTarget(target);
    new THREE.QuadMesh(material).render(renderer);
    renderer.setRenderTarget(null);
    material.dispose();
    return target;
  };
  const p = uv().mul(SIZE), e = 0.008;
  const slope = vec2(slab(p.add(vec2(e, 0))).x, slab(p.add(vec2(0, e))).x).sub(slab(p).x).div(e);
  const puddles = smoothstep(-0.12, 0.3, mx_fractal_noise_float(p.mul(0.62).add(4.2), 3));
  const normals = bake(vec4(vec3(slope.negate().mul(1.6), 1).normalize().mul(0.5).add(0.5), 1));
  const orm = bake(vec4(
    smoothstep(-0.01, 0.09, slab(p).y).mul(0.8).add(0.2),
    puddles.mul(-0.62).add(0.8).add(mx_noise_float(p.mul(9)).mul(0.09)),
    puddles, 1));

  const packed = texture(orm.texture, uv());
  const wetness = packed.b;
  const stone = on('pbr') ? new THREE.MeshStandardNodeMaterial({ roughness: on('roughness') ? 1 : 0.8 }) : new THREE.MeshLambertNodeMaterial();
  const tone = on('noise') ? packed.g.mul(0.5).add(0.6) : float(0.9);
  stone.colorNode = color(0x565b60).mul(tone).mul(wetness.mul(-0.5).add(1));
  if (on('normal')) stone.normalMap = normals.texture;
  if (on('roughness')) stone.roughnessMap = orm.texture;
  if (on('aomap')) stone.aoMap = orm.texture;
  const quay = add(new THREE.PlaneGeometry(SIZE, SIZE), stone, { casts: false });
  quay.rotation.x = -Math.PI / 2;
  quay.position.set(EDGE + SIZE / 2, 0, -4 + SIZE / 2);
  add(merged([box(SIZE, 2.4, 0.3, EDGE + SIZE / 2, -1.21, -3.86), box(0.3, 2.4, SIZE, EDGE + 0.16, -1.21, 2)]), rock, { casts: false });

  // wet stone shows the scene: one planar reflection, on the quay only
  // as many samples as the scene pass: the water reads the depth buffer in both, and WebGPU rejects a mix
  const mirror = reflector({ resolutionScale: 0.5, bounces: false, samples: renderer.samples });
  mirror.uvNode = mirror.uvNode.add(mx_noise_vec3(positionWorld.xz.mul(vec2(9, 3))).xy.mul(vec2(0.002, 0.012)));
  mirror.target.position.z = 0.002;
  const toEye = cameraPosition.sub(positionWorld).normalize();
  const grazing = normalWorldGeometry.dot(toEye).saturate().oneMinus().pow(3).mul(0.85).add(0.1);
  // five looks up and down: wet stone draws a lamp out into a soft streak
  const drawn = [-2, -1, 1, 2].reduce((sum, i) => sum.add(mirror.sample(mirror.uvNode.add(vec2(0, i * 0.018))).rgb.min(0.5)), mirror.rgb.min(0.5)).div(5);
  const shine = drawn.mul(wetness.mul(0.85).add(0.15)).mul(grazing);

  // the slipway: shallow water over stone, lit by the lantern on its post
  const net = Fn(([q, t]) => {
    const a = mx_worley_noise_float(vec3(q.mul(2.2), t)), b = mx_worley_noise_float(vec3(q.mul(2.9).add(vec2(5.2, 1.3)), t.mul(1.3)));
    return a.min(b).pow(2).mul(3);
  });
  const under = float(WATER).sub(positionWorld.y);
  const lightNet = net(positionWorld.xz, clock.mul(0.5)).mul(smoothstep(0, 0.08, under).mul(smoothstep(1.6, 0.3, under)));
  const slip = solid({ color: 0x6b665a, roughness: 0.8 });
  const slipTone = on('noise') ? height(positionWorld.mul(1.7)).mul(0.35).add(0.75) : float(0.75);
  const slipMesh = add(new THREE.PlaneGeometry(9, 12), slip, { casts: false });
  slipMesh.rotation.set(-Math.PI / 2 - SLIP, 0, 0, 'XYZ');
  slipMesh.position.set(EDGE - 4.4, -0.43, 1);

  // water: own surface, because the quay already has the one reflection
  if (on('water')) {
    const waves = [[1, 0.3, 1.7, 0.028, 1.1], [-0.4, 1, 2.9, 0.014, 1.6], [0.7, -0.8, 5.3, 0.006, 2.3]];
    const surface = Fn(([q]) => {
      let sum = vec3(0);
      for (const [x, y, f, h, s] of waves) {
        const dir = new THREE.Vector2(x, y).normalize(), phase = q.dot(vec2(dir.x, dir.y)).mul(f).add(clock.mul(s));
        sum = sum.add(vec3(phase.sin().mul(h), phase.cos().mul(h * f * dir.x), phase.cos().mul(h * f * dir.y)));
      }
      return sum;
    });
    const water = new THREE.MeshStandardNodeMaterial({ transparent: true, roughness: 0.16, metalness: 0 });
    water.positionNode = positionGeometry.add(vec3(0, 0, surface(positionGeometry.xy).x));
    const wave = surface(positionGeometry.xy);                 // per pixel: the plane is far too large for vertex normals
    const ripple = mx_noise_vec3(vec3(positionGeometry.xy.mul(vec2(2.2, 4)), clock.mul(0.6))).xy.mul(0.07);
    water.normalNode = transformNormalToView(vec3(wave.yz.negate().add(ripple), 1).normalize());
    const depth = positionView.z.sub(perspectiveDepthToViewZ(viewportDepthTexture().r, cameraNear, cameraFar)).max(0);
    const deep = smoothstep(0.1, 3.2, depth);
    const fresnel = normalView.dot(positionViewDirection).saturate().oneMinus().pow(5).mul(0.9).add(0.04);
    const foam = smoothstep(0.12, 0, depth.add(mx_noise_float(positionWorld.xz.mul(7).add(clock.mul(0.3))).mul(0.08)));
    water.colorNode = mix(mix(color(0x2c6f70), color(0x05222b), deep), color(0x9fb0b4), foam.mul(0.7));
    // the town's windows on the water: columns that point at the visitor, broken by the ripples
    const column = smoothstep(0.12, 0.5, mx_noise_float(vec2(positionWorld.x.div(positionWorld.z.negate().add(6.6)).mul(26), 3.7)));
    const broken = smoothstep(-0.05, 0.4, mx_noise_float(vec3(positionWorld.x.mul(0.7), positionWorld.z.mul(1.6), clock.mul(0.7))));
    const lamps = color(0xffa447).mul(column).mul(broken).mul(smoothstep(-6, -27, positionWorld.z)).mul(on('emissive') ? 0.5 : 0);
    water.emissiveNode = color(0x35566b).mul(fresnel).mul(0.5).add(lamps);
    water.opacityNode = mix(float(0.1), float(0.96), deep).max(foam.mul(0.8)).max(fresnel);
    const sea = new THREE.Mesh(new THREE.PlaneGeometry(90, 44, 220, 120), water);
    sea.rotation.x = -Math.PI / 2;
    sea.position.set(0, WATER, -16);
    scene.add(sea);
  }

  // built things
  const boat = new THREE.Group();
  if (on('models')) {
    const cratesAt = [[0.52, 2.15, 0, -1.6, 0.2], [0.46, 2.68, 0, -1.35, -0.3], [0.42, 2.3, 0.52, -1.55, 0.5], [0.5, 4.9, 0, -0.35, 0.3]];
    add(merged([loft(random), ...cratesAt.map(([s, x, y, z, r]) => crate(s, x, y, z, r))]), wood);
    add(pier(random), wood, { casts: false });
    add(merged([barrel(3.35, -1.35), barrel(3.9, -1.55, 0.25, 0.74), barrel(3.72, -0.95, 0.22, 0.62)]), wood);
    const painted = solid({ color: 0x7d1a22, roughness: 0.55 });
    painted.side = THREE.DoubleSide;
    add(hull(), painted, { casts: false, parent: boat });
    add(merged([box(0.24, 0.04, 1.1, 0.35, 0.28, 0), box(0.24, 0.04, 1.14, -0.55, 0.28, 0), beam([-1.2, 0.42, 0.35], [1, 0.4, 0.2], 0.05)]), wood, { casts: false, parent: boat });
    boat.position.set(-3.3, WATER + 0.06, -2.6);
    boat.rotation.y = 0.5;
    scene.add(boat);
    const { walls, windows } = town(random);
    const houses = add(walls, solid({ color: 0x1d2a33, roughness: 0.9 }), { casts: false });
    // a window half behind a roof looks like a fault: keep the ones the visitor sees whole
    const from = new THREE.Vector3(0.1, 1.42, 6.6), ray = new THREE.Raycaster();
    const whole = windows.filter(([x, y, z]) => [[-0.3, -0.4], [0.3, -0.4], [-0.3, 0.4], [0.3, 0.4]].every(([a, b]) => {
      const corner = new THREE.Vector3(x + a, y + b, z);
      ray.far = from.distanceTo(corner) - 0.05;
      ray.set(from, corner.sub(from).normalize());
      return !ray.intersectObject(houses).length;
    }));
    if (on('instances')) {
      const panes = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.42, 0.62), new THREE.MeshBasicNodeMaterial(), whole.length);
      const bar = (v, at) => smoothstep(0.05, 0.09, v.sub(at).abs());
      panes.material.colorNode = vec3(bar(uv().x, 0.5).mul(bar(uv().y, 0.36)).mul(bar(uv().y, 0.68)).mul(0.85).add(0.15));
      const at = new THREE.Matrix4(), glow = new THREE.Color();
      whole.forEach(([x, y, z, r], i) => {
        panes.setMatrixAt(i, at.makeTranslation(x, y, z));
        panes.setColorAt(i, glow.setHSL(0.075 + r * 0.03, 0.85, 0.5).multiplyScalar(on('emissive') ? 0.35 + r * r * 1.5 : 0.08));
      });
      scene.add(panes);
    }
  }

  // the bollard: the dark object that needs an edge
  const bollardIron = iron.clone();
  if (on('rim')) {
    const rim = normalView.dot(positionViewDirection).saturate().oneMinus().pow(3);
    bollardIron.emissiveNode = color(0x8fb7d9).mul(rim).mul(normalWorld.y.mul(0.5).add(0.5)).mul(1.1);
  }
  add(new THREE.LatheGeometry([[0, 0], [0.24, 0], [0.24, 0.05], [0.15, 0.09], [0.13, 0.38], [0.2, 0.46], [0.22, 0.52], [0.17, 0.59], [0, 0.62]]
    .map(([a, b]) => new THREE.Vector2(a, b)), 40).translate(-0.78, 0, 0.5), bollardIron);
  const rope = solid({ color: 0x8a7a5e, roughness: 0.95 });
  add(merged([0, 1, 2, 3].map((i) => new THREE.TorusGeometry(0.17 - (i % 2) * 0.006, 0.026, 8, 40).rotateX(Math.PI / 2 + 0.06 * (i % 3 - 1)).translate(-0.78, 0.15 + i * 0.05, 0.5))), rope);

  // instanced stones along the edge of the quay and at the foot of the slipway
  if (on('instances')) {
    const pebble = new THREE.IcosahedronGeometry(0.1, 0);       // no smooth normals: broken stone, not balls
    const count = 90, stones = new THREE.InstancedMesh(pebble, rock, count), place = new THREE.Object3D();
    for (let i = 0; i < count; i++) {
      const z = 4.4 - random() * 7.5, spread = random();
      place.position.set(EDGE - 0.1 - spread * spread * 1.6, -0.42 + (z - 1) * 0.1, z);
      place.rotation.set(i, i * 1.7, 0);
      place.scale.set(0.6 + random() * 1.1, 0.5 + random() * 0.5, 0.6 + random() * 0.9);
      place.updateMatrix();
      stones.setMatrixAt(i, place.matrix);
    }
    stones.receiveShadow = on('shadows');
    stones.computeBoundingSphere();
    scene.add(stones);
  }

  // lanterns
  const glass = new THREE.MeshStandardNodeMaterial({ color: 0x20140a, emissive: WARM, emissiveIntensity: on('emissive') ? 5 : 0 });
  const lamps = [[2.45, 1.52, -0.8, 5], [4.6, 1.52, -0.8, 5], [EDGE - 0.17, 1.5, 0.6, 7]];
  const lights = lamps.map(([x, y, z, power]) => {
    add(tube(0.075, 0.075, 0.17, x, y, z, 16), glass, { casts: false });
    const light = new THREE.PointLight(WARM, on('emissive') ? power : 0, 7);
    light.position.set(x, y, z);
    light.userData.power = light.intensity;
    scene.add(light);
    return light;
  });
  add(merged(lamps.flatMap(([x, y, z]) => [tube(0.1, 0.1, 0.03, x, y - 0.1, z), tube(0.03, 0.11, 0.09, x, y + 0.13, z), tube(0.012, 0.012, 0.3, x, y + 0.3, z, 6),
    ...[0, 1, 2, 3].map((i) => tube(0.006, 0.006, 0.2, x + Math.cos(i * 1.571) * 0.09, y, z + Math.sin(i * 1.571) * 0.09, 6))])), iron, { casts: false });
  add(merged([tube(0.045, 0.06, 2.6, EDGE + 0.06, 0.7, 0.6), box(0.36, 0.05, 0.05, EDGE - 0.08, 1.96, 0.6)]), wood);

  // the tray of candles, the thing the page is about
  const tray = new THREE.Group();
  tray.position.set(0.12, 0, 3.05);
  scene.add(tray);
  add(crate(0.5, 0, 0, 0, 0.35), wood, { parent: tray });
  add(crate(0.42, 0.52, 0, 0.12, -0.2), wood, { parent: tray });
  const candles = [[-0.13, 0.5, 0.1, 0.062, 0.3], [0.03, 0.5, -0.1, 0.075, 0.42], [0.13, 0.5, 0.12, 0.055, 0.17], [-0.17, 0.5, -0.13, 0.05, 0.22], [0.5, 0.42, 0.08, 0.08, 0.26], [0.63, 0.42, 0.19, 0.05, 0.14]];
  const tall = uv().y;                                         // on a cylinder: 0 at the foot, 1 at the top
  const wax = on('sss') ? new THREE.MeshSSSNodeMaterial({ color: 0xe8d3ae, roughness: 0.5 }) : solid({ color: 0xe8d3ae, roughness: 0.5 });
  if (on('sss')) {
    wax.thicknessColorNode = color(0xffa24a).mul(smoothstep(0.1, 1, tall)).mul(lit.mul(0.92).add(0.08));
    wax.thicknessDistortionNode = float(0.3);
    wax.thicknessAmbientNode = float(0.12);
    wax.thicknessAttenuationNode = float(0.5);
    wax.thicknessPowerNode = float(3);
    wax.thicknessScaleNode = float(3);
  }
  const candle = ([x, y, z, r, h], n) => {                     // a rim that has burnt down unevenly around a melt pool
    const g = new THREE.LatheGeometry([[r * 1.03, 0], [r, h * 0.5], [r * 0.97, h - 0.012], [r * 0.93, h], [r * 0.84, h - 0.002], [r * 0.7, h - 0.014], [0.001, h - 0.016]].map(([a, b]) => new THREE.Vector2(a, b)), 32);
    const p = g.attributes.position, t = g.attributes.uv;
    for (let i = 0; i < p.count; i++) {
      const turn = Math.atan2(p.getZ(i), p.getX(i)), high = p.getY(i) / h;
      if (p.getY(i) > h - 0.013 && Math.hypot(p.getX(i), p.getZ(i)) > r * 0.8) p.setY(i, p.getY(i) + Math.sin(turn * 2 + n) * 0.004 + Math.sin(turn * 5 + n * 2) * 0.002);
      t.setY(i, high);
    }
    g.computeVertexNormals();
    return g.translate(x, y, z);
  };
  add(merged(candles.map(candle)), wax, { parent: tray });
  add(merged(candles.map(([x, y, z, , h]) => tube(0.004, 0.005, 0.035, x, y + h + 0.015, z, 6))), iron, { casts: false, parent: tray });
  const flame = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false });
  const sway = sin(clock.mul(7).add(hash(instanceIndex).mul(20))).mul(0.006).add(sin(clock.mul(2.3).add(instanceIndex.toFloat())).mul(0.006));
  flame.positionNode = positionLocal.add(vec3(sway.mul(smoothstep(0, 0.09, positionGeometry.y)), 0, 0));
  flame.colorNode = mix(color(0xff7a1f), color(0xffd890), smoothstep(0.075, 0.015, positionGeometry.y)).mul(on('emissive') ? 7 : 1);
  flame.opacityNode = lit;
  const drop = new THREE.LatheGeometry([[0, 0], [0.011, 0.012], [0.014, 0.026], [0.009, 0.055], [0, 0.085]].map(([a, b]) => new THREE.Vector2(a, b)), 16);
  const flames = new THREE.InstancedMesh(drop, flame, candles.length);
  candles.forEach(([x, y, z, , h], i) => flames.setMatrixAt(i, new THREE.Matrix4().makeTranslation(x, y + h + 0.02, z)));
  tray.add(flames);
  const candleLight = new THREE.PointLight(0xff9a45, 1.7, 5);
  candleLight.position.set(0.16, 1.3, -0.3);
  tray.add(candleLight);

  // air: sky, fog, drizzle, moon
  const tint = color(NIGHT);
  const up = positionWorldDirection.y;
  const moonward = positionWorldDirection.dot(vec3(...moonFrom)).max(0);
  const cloud = mx_fractal_noise_float(positionWorldDirection.mul(vec3(3, 9, 3)), 3).mul(0.5).add(0.5);
  scene.backgroundNode = mix(tint, color(0x060d14), smoothstep(0.02, 0.55, up)).add(color(0x5d86a6).mul(moonward.pow(14)).mul(cloud).mul(0.55));
  if (on('fog')) {
    const drift = mx_noise_float(positionWorld.mul(0.35).add(vec3(clock.mul(0.08), 0, 0))).mul(0.35).add(1);
    scene.fogNode = fog(tint, exponentialHeightFogFactor(float(0.022).mul(drift), float(1.6)));
  }
  let drizzle;
  if (on('particles')) {
    const a = hash(instanceIndex), b = hash(instanceIndex.add(1000)), c = hash(instanceIndex.add(2000));
    const fall = clock.mul(a.mul(0.25).add(0.75)).add(b).fract();
    const rain = new THREE.SpriteNodeMaterial({ transparent: true, depthWrite: false });
    const x = a.sub(0.5).mul(9).add(fall.mul(0.45)), y = fall.oneMinus().mul(4.6), z = c.mul(8.5).sub(4);
    rain.positionNode = vec3(x, y, z);
    rain.rotationNode = float(0.1);
    rain.scaleNode = vec2(0.006, b.mul(0.07).add(0.05));
    const roofed = x.greaterThan(1.2).and(z.lessThan(-0.6)).and(y.lessThan(4));      // dry inside the loft
    rain.colorNode = color(0xb9d3e6);
    rain.opacityNode = smoothstep(0.5, 0.1, uv().sub(0.5).length()).mul(c.mul(0.26).add(0.1)).mul(roofed.select(0, 1));
    drizzle = new THREE.Sprite(rain);
    drizzle.frustumCulled = false;
    scene.add(drizzle);
  }

  // the image: scene with occlusion and fog, shafts, bloom, ACES, grading, anti-aliasing
  const pipeline = new THREE.RenderPipeline(renderer);
  const cube = gradeCube(0x12384a, 0xffc98a, 0.2);
  // pipeline.dispose() leaves every pass's render target on the graphics card, so each pass is freed here
  const freeImage = () => pipeline.outputNode.traverse((node) => node.dispose());
  function buildImage({ occlusion, rays, glow }) {
    freeImage();
    const scenePass = pass(scene, camera);
    if (occlusion) {
      const before = pass(scene, camera, { samples: 0 });
      before.transparent = false;
      before.setMRT(mrt({ output: normalView }));
      const shade = ao(before.getTextureNode('depth'), before.getTextureNode(), camera);
      shade.resolutionScale = 0.5;
      shade.radius.value = 0.4;
      scenePass.contextNode = builtinAOContext(shade.getTextureNode().sample(screenUV).r);
    }
    let image = scenePass.getTextureNode();
    if (rays) {
      const depth = scenePass.getTextureNode('depth'), shafts = godrays(depth, camera, sun);
      shafts.getTextureNode().value.type = THREE.HalfFloatType;
      shafts.density.value = 6;
      shafts.maxDensity.value = 0.34;
      shafts.distanceAttenuation.value = 1;
      image = depthAwareBlend(image, bilateralBlur(shafts.getTextureNode()).getTextureNode(), depth, camera, { blendColor: color(0x9fc0da) });
    }
    if (glow) image = image.add(bloom(image, 0.35, 0.5, 1));
    let toned = renderOutput(image);
    if (on('grade')) toned = lut3D(toned, texture3D(cube), 16, 1);
    pipeline.outputColorTransform = false;
    pipeline.outputNode = fxaa(toned);
    pipeline.needsUpdate = true;
  }

  function setTier(name) {
    const { pixelRatio, shadow, drops } = TIERS[name], low = name === 'low', high = name === 'high';
    renderer.setPixelRatio(Math.min(devicePixelRatio, pixelRatio));
    // resizing the shadows' map in use fails on both renderers, and this one is drawn only once anyway
    if (!sun.shadow.map) sun.shadow.mapSize.set(shadow, shadow);
    sun.shadow.needsUpdate = true;
    if (drizzle) drizzle.count = drops;
    const reflects = on('reflection') && !low;
    stone.emissiveNode = reflects ? shine : null;
    if (reflects) quay.add(mirror.target); else mirror.target.removeFromParent();
    stone.needsUpdate = true;
    slip.colorNode = color(0x6b665a).mul(slipTone).mul(on('caustics') && !low ? lightNet.mul(3).add(0.7) : float(1));
    slip.needsUpdate = true;
    buildImage({ occlusion: on('gtao') && high, rays: on('rays') && on('shadows') && high, glow: on('bloom') && !low });
  }

  let candlesLit = true;
  const pointer = new THREE.Vector2(), eye = new THREE.Vector2();
  function update(seconds, step = 0) {
    clock.value = seconds;
    const ease = step ? 1 - Math.exp(-step * 6) : 1;
    lit.value += ((candlesLit ? 1 : 0) - lit.value) * ease;
    eye.lerp(pointer, step ? 1 - Math.exp(-step * 2) : 1);
    const flicker = Math.sin(seconds * 11) * 0.04 + Math.sin(seconds * 6.3 + 1) * 0.05;
    candleLight.intensity = 1.7 * lit.value * (1 + flicker);
    lights.forEach((light, i) => { light.intensity = light.userData.power * (1 + 0.04 * Math.sin(seconds * 5 + i * 2)); });
    boat.position.y = WATER + 0.06 + Math.sin(seconds * 0.9) * 0.025;
    boat.rotation.x = Math.sin(seconds * 0.7) * 0.03;
    boat.rotation.z = Math.sin(seconds * 0.55 + 1) * 0.02;
    const wide = camera.aspect > 1;
    camera.position.set((wide ? 0.1 : 0.05) + eye.x * 0.18, 1.42 + eye.y * 0.06, wide ? 6.6 : 7.3);
    camera.lookAt(wide ? 0.25 : 0.1, wide ? 1.75 : 1.4, 0);
  }

  const draw = () => pipeline.render();
  const fit = () => {
    const { clientWidth: w, clientHeight: h } = canvas;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.fov = w > h ? 41 : 48;
    camera.updateProjectionMatrix();
    update(clock.value);
    draw();
  };
  setTier(tier);
  update(4);
  const observer = new ResizeObserver(fit);
  observer.observe(canvas);
  fit();

  return {
    renderer, scene, camera, sun, pipeline, setTier, update, draw, pointer,
    get candlesLit() { return candlesLit; },
    set candlesLit(value) { candlesLit = value; },
    dispose() {
      renderer.setAnimationLoop(null);
      observer.disconnect();
      scene.traverse((object) => {
        object.geometry?.dispose();
        for (const material of [object.material].flat().filter(Boolean)) {
          for (const value of Object.values(material)) if (value?.isTexture) value.dispose();
          material.dispose();
        }
      });
      normals.dispose();
      orm.dispose();
      cube.dispose();
      scene.environment?.dispose();
      freeImage();
      mirror.dispose();
      sun.shadow.dispose();
      pipeline.dispose();
      renderer.dispose();
    },
  };
}
