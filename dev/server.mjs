// Local stand-in for Telegram Serverless: runs the real endpoint on node:sqlite.  node dev/server.mjs [--check]
import { registerHooks } from 'node:module';
import { DatabaseSync } from 'node:sqlite';
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import assert from 'node:assert';

const d = new DatabaseSync(':memory:');
d.exec(`CREATE TABLE peers (id TEXT PRIMARY KEY, room TEXT NOT NULL, name TEXT NOT NULL, seen INTEGER NOT NULL);
CREATE TABLE signals (id INTEGER PRIMARY KEY AUTOINCREMENT, room TEXT NOT NULL, from_peer TEXT NOT NULL, to_peer TEXT NOT NULL, data TEXT NOT NULL, created INTEGER NOT NULL)`);
globalThis.__sdk = {
  sql: (s, ...v) => ({ text: s.join('?'), v }),
  db: { all: async (q) => d.prepare(q.text).all(...q.v), run: async (q) => d.prepare(q.text).run(...q.v) },
  EndpointError: class extends Error { constructor(m, p) { super(m); this.parameters = p; } },
};
registerHooks({
  resolve: (s, c, next) => s === 'sdk' || s === 'sdk/db' ? { url: 'data:text/javascript,export const {sql,db,EndpointError}=globalThis.__sdk', shortCircuit: true } : next(s, c),
  load: (u, c, next) => u.includes('/tgcloud/') ? next(u, { ...c, format: 'module' }) : next(u, c),
});
const { default: sync } = await import('../tgcloud/endpoints/sync.js');
const as = (id, input) => sync(input, { initData: { user: { id, first_name: 'P' + id } } });

if (process.argv.includes('--check')) {
  const room = 'TESTROOM', s = (n) => ('sess' + n).padEnd(8, 'x');
  const a = await as(1, { room, sess: s(1) });
  const b = await as(2, { room, sess: s(2), out: [{ to: a.me, data: 'hi' }, { to: '99-nobody', data: 'x' }] });
  const got = await as(1, { room, sess: s(1) });
  assert.deepEqual(got.msgs.map((m) => [m.from, m.data]), [[b.me, 'hi']]);
  assert.equal((await as(1, { room, sess: s(1), after: got.msgs[0].id })).msgs.length, 0);
  assert.equal((await as(3, { room, sess: s(3) })).msgs.length, 0); // others can't read it
  for (const n of [4, 5, 6]) await as(n, { room, sess: s(n) });
  await assert.rejects(as(7, { room, sess: s(7) }), /full/);
  await as(6, { room, sess: s(6) }); // a member of a full room can still poll
  await assert.rejects(as(1, { room: 'bad', sess: s(1) }), /Bad/);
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
    const file = { '/': 'index.html', '/app.js': 'app.js' }[path];
    if (!file) return res.writeHead(404).end();
    res.setHeader('content-type', file.endsWith('js') ? 'text/javascript' : 'text/html');
    res.end(await readFile(new URL('../public/' + file, import.meta.url)));
  } catch (e) { console.error(e); res.writeHead(400).end(e.message); }
}).listen(5178, '127.0.0.1', () => console.log('http://localhost:5178'));
