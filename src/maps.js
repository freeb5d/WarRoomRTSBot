// CONTRACT (stub, owned by the maps agent). x is east, z is south, map is centred on 0,0.
import * as THREE from 'three';
import { part } from './geo.js';
/** starts: up to 6 [x, z] base positions; players = starts.length */
export const MAPS = [{ id: 'dustline', name: 'Dustline', size: 260, starts: [[-90, -60], [0, -90], [90, -60], [90, 60], [0, 90], [-90, 60]] }];
/** -> { heightAt(x,z), passable(x,z), terrain: geometry, props: [{ geometry, transforms: Matrix4[] }], resources: [[x,z]] } */
export function buildMap(id) {
  const m = MAPS.find((x) => x.id === id);
  return { heightAt: () => 0, passable: () => true, terrain: part(new THREE.PlaneGeometry(m.size, m.size, 40, 40), '#b49a6a', [0, 0, 0], [-Math.PI / 2, 0, 0]), props: [], resources: [] };
}
/** Top-down lobby picture, square, WITHOUT start markers (the lobby draws those). */
export function drawPreview(canvas, id) { const g = canvas.getContext('2d'); g.fillStyle = '#b49a6a'; g.fillRect(0, 0, canvas.width, canvas.height); }
