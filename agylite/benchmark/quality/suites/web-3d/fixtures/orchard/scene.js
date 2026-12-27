import * as THREE from 'three';

const canvas = document.getElementById('orchard');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(window.devicePixelRatio);
renderer.shadowMap.enabled = true;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xcfe0e6);
scene.fog = new THREE.Fog(0xcfe0e6, 40, 110);
const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 200);
camera.position.set(0, 13, 44);
camera.lookAt(0, 1, 0);

scene.add(new THREE.HemisphereLight(0xdfeaf2, 0x6b7a4a, 1.1));
for (const [x, strength] of [[30, 1.6], [22, 0.6]]) {
  const sun = new THREE.DirectionalLight(0xfff0d0, strength);
  sun.position.set(x, 34, 18);
  sun.castShadow = true;
  sun.shadow.mapSize.set(4096, 4096);
  Object.assign(sun.shadow.camera, { left: -60, right: 60, top: 60, bottom: -60, far: 140 });
  scene.add(sun);
}

const ground = new THREE.Mesh(new THREE.PlaneGeometry(240, 240, 200, 200), new THREE.MeshStandardMaterial({ color: 0x8fa35a }));
ground.rotation.x = -Math.PI / 2;
ground.receiveShadow = true;
scene.add(ground);

let seed = 7;
const random = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
const greens = [0x5f7f35, 0x6f8f3c, 0x55752f, 0x7c9a45];
const trees = [];
for (let row = 0; row < 30; row++) {
  for (let column = 0; column < 30; column++) {
    const tree = new THREE.Group();
    tree.position.set((column - 14.5) * 2.6 + random(), 0, 22 - row * 2.6 + random());
    const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.16, 1.3, 24), new THREE.MeshStandardMaterial({ color: 0x6b5138 }));
    trunk.position.y = 0.65;
    trunk.castShadow = true;
    tree.add(trunk);
    const green = greens[Math.floor(random() * greens.length)];
    for (const [x, y, z, size] of [[0, 1.8, 0, 0.8], [0.45, 1.5, 0.2, 0.55], [-0.4, 1.55, -0.2, 0.5]]) {
      const crown = new THREE.Mesh(new THREE.SphereGeometry(size, 40, 30), new THREE.MeshStandardMaterial({ color: green, roughness: 0.9 }));
      crown.position.set(x, y, z);
      crown.castShadow = true;
      crown.receiveShadow = true;
      tree.add(crown);
    }
    for (let i = 0; i < 4; i++) {
      const apple = new THREE.Mesh(new THREE.SphereGeometry(0.09, 24, 16), new THREE.MeshStandardMaterial({ color: 0xb3342b }));
      const angle = random() * Math.PI * 2;
      apple.position.set(Math.cos(angle) * 0.75, 1.5 + random() * 0.7, Math.sin(angle) * 0.75);
      apple.castShadow = true;
      tree.add(apple);
    }
    scene.add(tree);
    trees.push(tree);
  }
}

function resize() {
  const { clientWidth, clientHeight } = canvas;
  renderer.setSize(clientWidth, clientHeight, false);
  camera.aspect = clientWidth / clientHeight;
  camera.updateProjectionMatrix();
}

function animate() {
  requestAnimationFrame(animate);
  resize();
  const time = performance.now() / 1000;
  trees.forEach((tree) => {
    const wind = new THREE.Vector3(Math.sin(time + tree.position.x), 0, Math.cos(time * 0.8 + tree.position.z)).multiplyScalar(0.03);
    tree.rotation.set(wind.z, 0, wind.x);
    tree.traverse((part) => { if (part.material) part.material.needsUpdate = true; });
  });
  renderer.render(scene, camera);
}
animate();
