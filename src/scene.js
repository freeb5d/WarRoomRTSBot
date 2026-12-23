// One lighting setup for the game and the previews, so models are judged as players see them.
import * as THREE from 'three';

export function makeScene(canvas) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
  renderer.shadowMap.enabled = true;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#b9a98a');
  scene.add(new THREE.HemisphereLight('#dfe9f5', '#8a7450', 1.5));
  const sun = new THREE.DirectionalLight('#ffe2b0', 3.2);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.bias = -0.0006;
  sun.shadow.normalBias = 0.05;
  scene.add(sun, sun.target);
  const camera = new THREE.PerspectiveCamera(35, 1, 1, 1500);
  /** Classic RTS view: look at (x, z) from the south, 50 degrees above the ground. */
  const look = (x, y, z, dist, pitch = 50, yaw = 0) => {
    const p = pitch * Math.PI / 180, r = Math.cos(p) * dist;
    camera.position.set(x + Math.sin(yaw) * r, y + Math.sin(p) * dist, z + Math.cos(yaw) * r);
    camera.lookAt(x, y, z);
    sun.position.set(x - 60, y + 110, z + 40); sun.target.position.set(x, y, z);
    const s = Math.min(dist * 0.55, 160), c = sun.shadow.camera;
    c.left = c.bottom = -s; c.right = c.top = s; c.far = 400; c.updateProjectionMatrix();
  };
  const resize = () => {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
  };
  addEventListener('resize', resize); resize();
  return { renderer, scene, camera, look };
}
