// Local stand-in for Telegram Serverless: runs the real endpoint on node:sqlite.  node dev/server.mjs [--check]
import { registerHooks } from 'node:module';
import { DatabaseSync } from 'node:sqlite';
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import assert from 'node:assert';

const d = new DatabaseSync(':memory:');
d.exec(`CREATE TABLE rooms (id TEXT PRIMARY KEY, host TEXT NOT NULL, settings TEXT NOT NULL, match TEXT, seen INTEGER NOT NULL);
CREATE TABLE peers (id TEXT PRIMARY KEY, room TEXT NOT NULL, name TEXT NOT NULL, photo TEXT, joined INTEGER NOT NULL, seen INTEGER NOT NULL,
  army TEXT, start INTEGER NOT NULL DEFAULT -1, team INTEGER NOT NULL DEFAULT 0, ready INTEGER NOT NULL DEFAULT 0);
CREATE TABLE signals (id INTEGER PRIMARY KEY AUTOINCREMENT, room TEXT NOT NULL, from_peer TEXT NOT NULL, to_peer TEXT NOT NULL, data TEXT NOT NULL, created INTEGER NOT NULL)`);
// The real platform refuses writes sent through db.all / db.get, even with RETURNING.
const reading = (q) => { if (!/^\s*SELECT/i.test(q.text)) throw new Error('Read query looks like a write one'); return true; };
globalThis.__sdk = {
  sql: (s, ...v) => ({ text: s.join('?'), v }),
  db: { all: async (q) => reading(q) && d.prepare(q.text).all(...q.v), get: async (q) => (reading(q) && d.prepare(q.text).get(...q.v)) ?? null, run: async (q) => d.prepare(q.text).run(...q.v) },
  EndpointError: class extends Error { constructor(m, p) { super(m); this.parameters = p; } },
};
registerHooks({
  resolve: (s, c, next) => s === 'sdk' || s === 'sdk/db' ? { url: 'data:text/javascript,export const {sql,db,EndpointError}=globalThis.__sdk', shortCircuit: true } : next(s, c),
  load: (u, c, next) => u.includes('/tgcloud/') ? next(u, { ...c, format: 'module' }) : next(u, c),
});
const { default: sync } = await import('../tgcloud/endpoints/sync.js');
const { MAP_PLAYERS } = await import('../tgcloud/lib/rules.js');
const as = (id, input) => sync(input, { initData: { user: { id, first_name: 'P' + id, last_name: 'Test', photo_url: id === 2 ? 'https://evil.example/x.svg' : 'https://t.me/i/userpic/320/a.svg' } } });

if (process.argv.includes('--check')) {
  const room = 'TESTROOM', s = (n) => ('sess' + n).padEnd(8, 'x');
  const go = (n, more) => as(n, { room, sess: s(n), ...more });
  const slot = (more) => ({ slot: { army: null, start: -1, team: 0, ready: false, ...more } });
  const a = await go(1), b = await go(2, { out: [{ to: a.me, data: 'hi' }, { to: '99-nobody', data: 'x' }] });
  const got = await go(1);
  assert.deepEqual(got.msgs.map((m) => [m.from, m.data]), [[b.me, 'hi']]);
  assert.equal((await go(1, { after: got.msgs[0].id })).msgs.length, 0);
  assert.equal((await go(3)).msgs.length, 0); // others can't read it
  assert.equal(got.host, a.me);
  assert.deepEqual(got.players.map((p) => [p.name, !!p.photo]).slice(0, 2), [['P1 Test', true], ['P2 Test', false]]);

  assert.equal((await go(1, slot({ start: 2, army: 'iran' }))).denied, null);
  assert.equal((await go(2, slot({ start: 2 }))).denied, 'SPOT_TAKEN');
  const set = { map: 'dustline', cash: 20000, superweapons: false, ai: [{ level: 'hard', start: 4 }] };
  assert.equal((await go(2, { settings: set })).settings.cash, 10000); // only the host may change rules
  await go(2, slot({ ready: true }));
  const h = await go(1, { settings: set });
  assert.equal(h.settings.cash, 20000);
  assert.ok(h.players.every((p) => !p.ready)); // new rules clear everyone's ready
  assert.equal((await go(2, slot({ start: 4 }))).denied, 'SPOT_TAKEN'); // by the computer
  await assert.rejects(go(1, { settings: { ...set, map: 'constructor' } }), /BAD/);
  await go(4); await go(5);
  await assert.rejects(go(7), /FULL/); // 5 people + 1 computer
  assert.equal((await go(1, { start: true })).denied, 'NOT_READY');
  for (const n of [2, 3, 4, 5]) await go(n, slot({ ready: true }));
  const m = (await go(1, { start: true })).match;
  assert.deepEqual(m.players.map((p) => p.start).sort(), [0, 1, 2, 3, 4, 5]);
  assert.ok(m.players.every((p) => p.army));
  assert.deepEqual((await go(3)).match, m); // every device gets the same match
  await assert.rejects(go(8), /FULL|STARTED/);
  await assert.rejects(as(1, { room: 'bad', sess: s(1) }), /BAD/);
  console.log('ok');
  process.exit();
}

createServer(async (req, res) => {
  const path = new URL(req.url, 'http://x').pathname;
  try {
    if (path === '/api/sync') {
      let body = ''; for await (const c of req) body += c;
      const input = JSON.parse(body);
      res.setHeader('content-type', 'application/json');
      return res.end(JSON.stringify(await as(parseInt(input.sess, 36) % 1e6, input)));
    }
    const file = path === '/' ? 'index.html' : path.slice(1);
    if (!/^([\w-]+\/)?[\w-]+\.\w+$/.test(file)) return res.writeHead(404).end();
    const type = { html: 'text/html', js: 'text/javascript', css: 'text/css', webp: 'image/webp', woff2: 'font/woff2' }[file.split('.').pop()];
    const data = await readFile(new URL('../public/' + file, import.meta.url)).catch(() => null);
    if (!data) return res.writeHead(404).end();
    res.setHeader('content-type', type ?? 'application/octet-stream');
    res.end(data);
  } catch (e) { res.writeHead(400).end(e.message); }
}).listen(5178, '127.0.0.1', () => console.log('http://localhost:5178'));
