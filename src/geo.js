// Shared low-poly kit. Every model is ONE non-indexed geometry with position, normal, color,
// so hundreds of copies draw as a single InstancedMesh.
import * as THREE from 'three';

const paint = (g, color) => {
  const c = new THREE.Color(color), n = g.attributes.position.count, a = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) c.toArray(a, i * 3);
  g.setAttribute('color', new THREE.BufferAttribute(a, 3));
  return g;
};
/** Turn any THREE geometry into a kit part: colour, then rotate (radians), then move. */
export function part(geometry, color, [x, y, z] = [0, 0, 0], [rx, ry, rz] = [0, 0, 0]) {
  const g = geometry.index ? geometry.toNonIndexed() : geometry;
  g.rotateX(rx).rotateY(ry).rotateZ(rz).translate(x, y, z);
  g.computeVertexNormals(); // flat, because vertices are not shared
  return paint(g, color);
}
export const box = (w, h, d, color, pos, rot) => part(new THREE.BoxGeometry(w, h, d), color, pos, rot);
export const cyl = (rTop, rBottom, h, color, pos, rot, sides = 10) => part(new THREE.CylinderGeometry(rTop, rBottom, h, sides), color, pos, rot);
/** Box whose top is narrower than its base: hulls, turrets, bunkers. */
export function wedge(w, h, d, topW, topD, color, pos, rot, shiftZ = 0) {
  const g = new THREE.BoxGeometry(w, h, d), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) if (p.getY(i) > 0) p.setXYZ(i, p.getX(i) * topW / w, p.getY(i), p.getZ(i) * topD / d + shiftZ);
  return part(g, color, pos, rot);
}
export function merge(parts) {
  const out = new THREE.BufferGeometry();
  for (const name of ['position', 'normal', 'color']) {
    const arrays = parts.map((g) => g.attributes[name].array), a = new Float32Array(arrays.reduce((n, x) => n + x.length, 0));
    let o = 0;
    for (const x of arrays) { a.set(x, o); o += x.length; }
    out.setAttribute(name, new THREE.BufferAttribute(a, 3));
  }
  out.computeBoundingSphere();
  return out;
}
export const material = () => new THREE.MeshLambertMaterial({ vertexColors: true });
