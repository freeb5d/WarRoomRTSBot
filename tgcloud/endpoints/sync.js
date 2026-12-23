// Lobby + WebRTC signalling in one poll: "I'm here, deliver these, give me mine."
import { db, EndpointError } from 'sdk';
import { sql } from 'sdk/db';

const MAX_PLAYERS = 6;
const ALIVE_SECONDS = 20;

export default async function (input, ctx) {
  const { room, sess, after = 0, out = [] } = input;
  if (!/^[A-Z0-9]{8}$/.test(room) || !/^[a-z0-9]{8}$/.test(sess) ||
      !Number.isSafeInteger(after) || !Array.isArray(out) || out.length > 60) {
    throw new EndpointError('Bad request', { code: 'BAD_REQUEST' });
  }
  const user = ctx.initData.user;
  const me = `${user.id}-${sess}`; // user id is verified, so nobody can pose as someone else
  const now = Math.floor(Date.now() / 1000);
  const alive = () => db.all(sql`SELECT id, name FROM peers WHERE room = ${room} AND seen > ${now - ALIVE_SECONDS} ORDER BY id`);

  const others = (await alive()).filter((p) => p.id !== me);
  // ponytail: two joins in the same instant can exceed the cap by one; make it atomic for the real lobby
  if (others.length >= MAX_PLAYERS) throw new EndpointError('Room is full', { code: 'ROOM_FULL' });

  const name = String(user.first_name || 'Player').slice(0, 40);
  await db.run(sql`INSERT INTO peers (id, room, name, seen) VALUES (${me}, ${room}, ${name}, ${now})
    ON CONFLICT(id) DO UPDATE SET room = excluded.room, name = excluded.name, seen = excluded.seen`);

  const ids = new Set(others.map((p) => p.id));
  for (const m of out) {
    if (!m || !ids.has(m.to) || typeof m.data !== 'string' || m.data.length > 20000) continue;
    await db.run(sql`INSERT INTO signals (room, from_peer, to_peer, data, created)
      VALUES (${room}, ${me}, ${m.to}, ${m.data}, ${now})`);
  }
  const msgs = await db.all(sql`SELECT id, from_peer AS "from", data FROM signals
    WHERE to_peer = ${me} AND room = ${room} AND id > ${after} ORDER BY id LIMIT 100`);
  return { me, peers: others, msgs };
}
