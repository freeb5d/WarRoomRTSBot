// Runs on GitHub Actions: one PNG per preview shot. node dev/shots.mjs [filter]
import { chromium } from 'playwright';
import { mkdirSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
mkdirSync('shots', { recursive: true });
const browser = await chromium.launch({ channel: 'chrome', args: ['--use-gl=angle', '--use-angle=swiftshader-webgl', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] });
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
let failed = false;
page.on('pageerror', (e) => { failed = true; console.error('PAGE ERROR', e.message); });
const url = pathToFileURL('public/preview.html').href;
await page.goto(url);
const shots = (await page.evaluate(() => window.SHOTS ?? [])).filter((s) => s.includes(process.argv[2] ?? ''));
if (!shots.length) { failed = true; console.error('no shots'); }
for (const s of shots) {
  await page.goto(`${url}?shot=${s}`);
  await page.waitForFunction(() => window.READY, null, { timeout: 60000 }).catch(() => { failed = true; });
  console.log(await page.evaluate(() => window.READY));
  await page.screenshot({ path: `shots/${s}.png` });
}
await browser.close();
process.exit(failed ? 1 : 0);
