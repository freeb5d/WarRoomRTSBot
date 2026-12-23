// End-to-end on GitHub Actions: three devices join one room, set up a match and start it.
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdirSync } from 'node:fs';
import assert from 'node:assert';
mkdirSync('shots', { recursive: true });
const server = spawn('node', ['dev/server.mjs'], { stdio: ['ignore', 'pipe', 'inherit'] });
await new Promise((ok) => server.stdout.once('data', ok));
const browser = await chromium.launch({ channel: 'chrome', args: ['--use-gl=angle', '--use-angle=swiftshader-webgl', '--enable-unsafe-swiftshader'] });
const errors = [];
const device = async (width, height, url, touch) => {
  const page = await (await browser.newContext({ viewport: { width, height }, hasTouch: touch, isMobile: touch })).newPage();
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto(url);
  await page.waitForSelector('#rows li', { timeout: 60000 });
  return page;
};
const shot = (page, name) => page.screenshot({ path: `shots/lobby-${name}.png`, timeout: 60000 });
try {
  const host = await device(1280, 720, 'http://localhost:5178/', false);
  const link = 'http://localhost:5178/?room=' + await host.textContent('#room');
  const wide = await device(844, 390, link, true), tall = await device(390, 844, link, true);
  await host.waitForFunction(() => document.querySelectorAll('#rows .ok').length === 2, null, { timeout: 60000 }); // both WebRTC links are up
  await host.click('#addai');
  await host.waitForFunction(() => document.querySelectorAll('#rows li').length === 4);
  // Two quick taps: the first places the host, the second the computer player.
  await host.click('.spot[aria-label="Free spot 1"]'); await host.click('.spot[aria-label="Free spot 2"]');
  await host.waitForFunction(() => document.querySelectorAll('.spot.taken').length === 2);
  assert.equal(await host.getAttribute('.spot:nth-child(2)', 'aria-label'), 'Spot of Computer');
  await host.click('#rows li:first-child .face'); await shot(host, 'armies'); await host.click('.card:nth-child(2)');
  await tall.click('.spot[aria-label="Free spot 3"]'); await wide.click('.spot[aria-label="Free spot 5"]');
  for (const p of [tall, wide]) { await p.waitForFunction(() => document.querySelector('.spot.me')); await p.click('#go'); await p.waitForFunction(() => document.querySelector('#go').textContent === 'Cancel ready'); }
  await host.waitForFunction(() => !document.querySelector('#go').disabled);
  await shot(host, 'desktop'); await shot(wide, 'phone-wide'); await shot(tall, 'phone-tall');
  await host.click('#go');
  for (const p of [host, wide, tall]) await p.waitForSelector('#hud:not([hidden])', { timeout: 60000 });
  await host.waitForTimeout(3000);
  await shot(host, 'match-desktop'); await shot(wide, 'match-phone'); await shot(tall, 'match-tall');
  assert.match(await host.textContent('#hud .ping'), /^Server \d+ ms, players \d+ ms$/);
  console.log(await host.textContent('#fps'));
  assert.deepEqual(errors, []);
  console.log('lobby ok');
} finally { await browser.close(); server.kill(); }
