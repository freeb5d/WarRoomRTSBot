// Lobby + WebRTC signalling in one poll: "I'm here, change this, deliver these, give me the room."
import { db, EndpointError } from 'sdk';
import { sql } from 'sdk/db';
import { MAX_PLAYERS, DEFAULTS, validSlot, cleanSettings, startBlocker, resolve } from '../lib/rules.js';

const ALIVE_SECONDS = 20;
const refuse = (code) => { throw new EndpointError(code, { code }); };

export default async function (input, ctx) {
  const { room, sess, after = 0, out = [], slot, settings, start } = input;
  if (!/^[A-Z0-9]{8}$/.test(room) || !/^[a-z0-9]{8}$/.test(sess) ||
      !Number.isSafeInteger(after) || !Array.isArray(out) || out.length > 60) refuse('BAD_REQUEST');
  const user = ctx.initData.user;
  const me = `${user.id}-${sess}`; // user id is verified, so nobody can pose as someone else
  const now = Math.floor(Date.now() / 1000), since = now - ALIVE_SECONDS;
  const alive = () => db.all(sql`SELECT id, name, photo, army, start, team, ready FROM peers WHERE room = ${room} AND seen > ${since} ORDER BY joined, id`);
  const getRoom = () => db.get(sql`SELECT host, settings, match FROM rooms WHERE id = ${room}`);

  let players = await alive();
  await db.run(sql`INSERT INTO rooms (id, host, settings, seen) VALUES (${room}, ${me}, ${JSON.stringify(DEFAULTS)}, ${now})
    ON CONFLICT(id) DO UPDATE SET seen = excluded.seen`);
  let r = await getRoom(), s = JSON.parse(r.settings);
  if (!players.some((p) => p.id === me)) {
    // ponytail: two joins in the same instant can exceed the cap by one; startBlocker still refuses the match
    if (players.length + s.ai.length >= MAX_PLAYERS) refuse('ROOM_FULL');
    if (r.match) refuse('STARTED');
  }
  const name = [user.first_name, user.last_name].filter(Boolean).join(' ').slice(0, 40) || 'Player';
  const photo = /^https:\/\/([\w-]+\.)*(t\.me|telegram\.org|telesco\.pe)\//.test(user.photo_url) ? user.photo_url : null;
  await db.run(sql`INSERT INTO peers (id, room, name, photo, joined, seen) VALUES (${me}, ${room}, ${name}, ${photo}, ${now}, ${now})
    ON CONFLICT(id) DO UPDATE SET room = excluded.room, name = excluded.name, photo = excluded.photo, seen = excluded.seen`);

  let denied = null;
  if (slot && !r.match) {
    if (!validSlot(slot) || typeof slot.ready !== 'boolean') refuse('BAD_REQUEST');
    // Claim the spot in one statement, so two players tapping it together can't both win.
    const taken = slot.start >= 0 && s.ai.some((a) => a.start === slot.start);
    if (!taken) await db.run(sql`UPDATE peers SET army = ${slot.army}, start = ${slot.start}, team = ${slot.team}, ready = ${slot.ready ? 1 : 0}
      WHERE id = ${me} AND (${slot.start} < 0 OR NOT EXISTS (SELECT 1 FROM peers p WHERE p.room = ${room} AND p.id <> ${me} AND p.start = ${slot.start} AND p.seen > ${since}))`);
    const claimed = await db.get(sql`SELECT start FROM peers WHERE id = ${me}`); // did the claim go through?
    if (taken || claimed.start !== slot.start) denied = 'SPOT_TAKEN';
  }

  players = await alive();
  if (!players.some((p) => p.id === r.host)) { // host left: the longest-waiting player takes over
    await db.run(sql`UPDATE rooms SET host = ${players[0].id} WHERE id = ${room} AND host = ${r.host}`);
    r = await getRoom();
  }
  if (r.host === me && !r.match) {
    if (settings) {
      const clean = cleanSettings(settings);
      if (!clean) refuse('BAD_REQUEST');
      if (players.length + clean.ai.length > MAX_PLAYERS) denied = 'ROOM_FULL';
      else {
        if (clean.map !== s.map) await db.run(sql`UPDATE peers SET start = -1 WHERE room = ${room}`);
        s = clean;
        await db.run(sql`UPDATE rooms SET settings = ${JSON.stringify(s)} WHERE id = ${room}`);
        await db.run(sql`UPDATE peers SET ready = 0 WHERE room = ${room}`); // people must agree to the new rules
        players = await alive();
      }
    }
    if (start) {
      denied = startBlocker(s, players, me);
      if (!denied) await db.run(sql`UPDATE rooms SET match = ${JSON.stringify(resolve(s, players))} WHERE id = ${room} AND match IS NULL`);
      r = await getRoom();
    }
  }

  const ids = new Set(players.map((p) => p.id));
  for (const m of out) {
    if (!m || m.to === me || !ids.has(m.to) || typeof m.data !== 'string' || m.data.length > 20000) continue;
    await db.run(sql`INSERT INTO signals (room, from_peer, to_peer, data, created)
      VALUES (${room}, ${me}, ${m.to}, ${m.data}, ${now})`);
  }
  const msgs = await db.all(sql`SELECT id, from_peer AS "from", data FROM signals
    WHERE to_peer = ${me} AND room = ${room} AND id > ${after} ORDER BY id LIMIT 100`);
  return { me, host: r.host, settings: s, match: r.match ? JSON.parse(r.match) : null, denied, msgs,
    players: players.map((p) => ({ ...p, ready: !!p.ready })) };
}
