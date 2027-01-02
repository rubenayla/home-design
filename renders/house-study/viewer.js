import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { bindWalk } from './walk.js';

const ui = (id) => document.getElementById(id);
const canvas = document.querySelector('canvas');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.shadowMap.autoUpdate = false;
const scene = new THREE.Scene();
scene.background = new THREE.Color(0xdce5eb);
const camera = new THREE.PerspectiveCamera(42, 1, 0.035, 160);
const orbit = new OrbitControls(camera, canvas);
orbit.maxPolarAngle = Math.PI * 0.51;
orbit.minDistance = 1;
orbit.maxDistance = 80;
const sun = new THREE.DirectionalLight(0xfff2d9, 2.45);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -26, right: 26, top: 26, bottom: -26, near: 1, far: 100 });
sun.shadow.camera.updateProjectionMatrix();
sun.shadow.normalBias = 0.018;
sun.shadow.bias = -0.00015;
scene.add(sun, new THREE.HemisphereLight(0xf4f8ff, 0xc3bca9, 1.1));

// Blender east, north, up become Three.js east, up, south.
const views = {
  outside: [
    [21, 17, 29],
    [0, 4, 0],
  ],
  roof: [
    [14, 35, 18],
    [0, 7, 0],
  ],
  terrace: [
    [4.1, 9.2, -3.4],
    [4, 8.5, 6],
  ],
  site: [
    [-47, 5, 10],
    [0, 3, 10],
  ],
  garage: [
    [-9, 6, -23],
    [0, 3, -6],
  ],
  entrance: [
    [13, 1.6, 1.5],
    [5.5, 1.6, 0.65],
  ],
  garden: [
    [1, 1.6, 16],
    [0, 3, 8],
  ],
  inside: [
    [-3.6, 1.6, 2.8],
    [0, 1.7, 7.8],
  ],
  bedroom: [
    [3.1, 4.8, 4.3],
    [5.4, 4.1, 2.7],
  ],
};
function draw() {
  const forward = camera.getWorldDirection(new THREE.Vector3());
  ui('north').style.transform = 'rotate(' + Math.atan2(forward.x, -forward.z) + 'rad)';
  renderer.render(scene, camera);
}
function resize() {
  camera.aspect = innerWidth / innerHeight;
  camera.fov = camera.aspect < 1 ? 76 : 42;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight, false);
  draw();
}
window.addEventListener('resize', resize);
orbit.addEventListener('change', draw);
bindWalk(camera, canvas, () => !orbit.enabled, draw);
function navigation(walk) {
  orbit.enabled = !walk;
  ui('orbit').setAttribute('aria-pressed', String(!walk));
  ui('walk').setAttribute('aria-pressed', String(walk));
  ui('help').textContent = walk
    ? 'Drag to look · Two-finger scroll to move · Pinch or Shift-scroll for height · WASD and Q/E'
    : 'Drag to rotate · Scroll to zoom · Right-drag to pan';
  if (!walk) orbit.update();
  draw();
}
function showView() {
  const [position, target] = views[ui('view').value];
  camera.position.fromArray(position);
  orbit.target.fromArray(target);
  camera.lookAt(orbit.target);
  navigation(['inside', 'garden', 'entrance', 'terrace', 'bedroom'].includes(ui('view').value));
}
ui('view').onchange = showView;
ui('walk').onclick = () => navigation(true);
ui('orbit').onclick = () => {
  if (!orbit.enabled) {
    orbit.target.copy(camera.position).addScaledVector(camera.getWorldDirection(new THREE.Vector3()), 8);
  }
  navigation(false);
};

function light() {
  // Solar time, ignoring refraction and local obstructions.
  const [hour, declination] = ui('sun').value.split(',').map(Number);
  const lat = THREE.MathUtils.degToRad(41);
  const dec = THREE.MathUtils.degToRad(declination);
  const angle = THREE.MathUtils.degToRad((hour - 12) * 15);
  const east = -Math.cos(dec) * Math.sin(angle);
  const up = Math.sin(lat) * Math.sin(dec) + Math.cos(lat) * Math.cos(dec) * Math.cos(angle);
  const south = Math.sin(lat) * Math.cos(dec) * Math.cos(angle) - Math.cos(lat) * Math.sin(dec);
  sun.position.set(east, up, south).multiplyScalar(55);
  ui('sunInfo').textContent =
    'Solar time · ' + Math.round(THREE.MathUtils.radToDeg(Math.asin(up))) + '° elevation';
  renderer.shadowMap.needsUpdate = true;
  draw();
}
ui('sun').onchange = light;
resize();
showView();
light();
if (innerWidth < 720) document.querySelector('details').open = false;

try {
  const { scene: model } = await new GLTFLoader().loadAsync('./house.glb');
  scene.add(model);
  model.traverse((object) => {
    if (!object.isMesh) return;
    object.castShadow = !object.material.transparent;
    object.receiveShadow = true;
  });
  const groups = ['SiteFlat', 'SiteSlope', 'PergolaEast', 'PergolaSouth', 'Approach'];
  const variants = groups.map((name) => model.getObjectByName(name));
  if (variants.some((group) => !group)) throw new Error('Missing terrain or pergola geometry');
  function update() {
    const cut = ui('cut').value;
    for (const group of variants) {
      group.visible = cut !== 'basement' && [ui('terrain').value, ui('pergola').value, 'Approach'].includes(group.name);
    }
    const level = { all: Infinity, upper: 6.05, ground: 2.9, basement: -0.25 }[cut];
    const planes = cut === 'all' ? [] : [new THREE.Plane(new THREE.Vector3(0, -1, 0), level)];
    model.traverse((object) => {
      if (!object.isMesh) return;
      object.material.clippingPlanes = planes;
      object.material.clipShadows = true;
    });
    renderer.shadowMap.needsUpdate = true;
    draw();
  }
  for (const id of ['cut', 'terrain', 'pergola']) ui(id).onchange = update;
  update();
} catch (error) {
  ui('error').textContent = 'Cannot open model. ' + error.message;
  console.error(error);
}
