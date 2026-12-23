// Lobby rules shared by the server and the front-end (src/ imports this file too).
export const MAX_PLAYERS = 6;
export const ARMIES = ['iran', 'usa', 'china', 'russia', 'israel', 'ukraine'];
export const CASH = [5000, 10000, 20000, 50000];
export const AI_LEVELS = ['easy', 'medium', 'hard'];
export const MAP_PLAYERS = { dustline: 6 }; // map id -> number of start spots
export const DEFAULTS = { map: 'dustline', cash: 10000, superweapons: true, ai: [] };

const int = (v, lo, hi) => Number.isInteger(v) && v >= lo && v <= hi;
/** army null = random, start -1 = random, team 0 = none */
export const validSlot = (s) => (s.army === null || ARMIES.includes(s.army)) && int(s.start, -1, MAX_PLAYERS - 1) && int(s.team, 0, 3);

/** Host settings from an untrusted client -> clean object, or null. */
export function cleanSettings(s) {
  if (!s || !Object.hasOwn(MAP_PLAYERS, s.map) || !CASH.includes(s.cash) || typeof s.superweapons !== 'boolean' || !Array.isArray(s.ai) || s.ai.length > MAX_PLAYERS - 1) return null;
  const ai = s.ai.map((a) => ({ level: a?.level, army: a?.army ?? null, start: a?.start ?? -1, team: a?.team ?? 0 }));
  return ai.every((a) => AI_LEVELS.includes(a.level) && validSlot(a)) ? { map: s.map, cash: s.cash, superweapons: s.superweapons, ai } : null;
}

/** Why the match can't start yet, or null. players: [{ id, army, start, team, ready }] */
export function startBlocker(room, players, hostId) {
  const all = [...players, ...room.ai], n = MAP_PLAYERS[room.map];
  if (all.length < 2) return 'NEED_PLAYERS';
  if (all.length > n) return 'MAP_TOO_SMALL';
  const spots = all.map((p) => p.start).filter((s) => s >= 0);
  if (spots.some((s) => s >= n) || new Set(spots).size !== spots.length) return 'SPOT_CONFLICT';
  if (all[0].team && all.every((p) => p.team === all[0].team)) return 'ONE_TEAM';
  if (players.some((p) => p.id !== hostId && !p.ready)) return 'NOT_READY';
  return null;
}

/** Fill every "random" once, on the server, so all devices get the same match. */
export function resolve(room, players, random = Math.random) {
  const pick = (list) => list[Math.floor(random() * list.length)];
  const all = [...players.map((p) => ({ ...p })), ...room.ai.map((a, i) => ({ ...a, id: 'ai-' + i, name: `Computer (${a.level})` }))];
  const free = Array.from({ length: MAP_PLAYERS[room.map] }, (_, i) => i).filter((i) => !all.some((p) => p.start === i));
  for (const p of all) {
    if (p.start < 0) { p.start = pick(free); free.splice(free.indexOf(p.start), 1); }
    p.army ??= pick(ARMIES);
  }
  return { map: room.map, cash: room.cash, superweapons: room.superweapons, seed: Math.floor(random() * 2 ** 31),
    players: all.map(({ id, name, army, start, team, level }) => ({ id, name, army, start, team, level })) };
}
