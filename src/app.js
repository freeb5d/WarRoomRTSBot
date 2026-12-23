import { FACTIONS } from './units.js';
import { MAPS, drawPreview } from './maps.js';
import { COMMANDERS } from './commanders.js';
import { ARMIES, CASH, AI_LEVELS, MAX_PLAYERS, MAP_PLAYERS, startBlocker } from '../tgcloud/lib/rules.js';
import { createNet } from './net.js';
import { createBattle } from './battle.js';

const tg = window.Telegram?.WebApp, BOT = 'WarRoomRTSBot';
const $ = (id) => document.getElementById(id);
const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids.filter((k) => k != null)); return e; };
const rand = (n, chars) => Array.from(crypto.getRandomValues(new Uint8Array(n)), (b) => chars[b % chars.length]).join('');

const wanted = new URLSearchParams(location.search).get('room') || tg?.initDataUnsafe?.start_param || '';
const room = /^[A-Z0-9]{8}$/.test(wanted) ? wanted : rand(8, 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789');
const sess = rand(8, 'abcdefghijklmnopqrstuvwxyz234567');
const net = createNet(), battle = createBattle($('field'));
let state = null, after = 0, pending = {}, flight = {}, timer = 0, busy = false, inMatch = false, note = '', target = null, fails = 0, lag = null, shownMap = null;

const SAY = {
  SPOT_TAKEN: 'That spot was just taken. Pick another one.', ROOM_FULL: 'The room is full.', STARTED: 'This match has already started. Ask for a new invite.',
  NEED_PLAYERS: 'Invite a friend or add a computer player.', MAP_TOO_SMALL: 'Too many players for this map.', SPOT_CONFLICT: 'Two players share a spot. Pick another one.',
  ONE_TEAM: 'Everyone is on the same team. Someone has to be the enemy.', NOT_READY: 'Waiting for everyone to be ready.',
};

// ---- server
function call(input) {
  if (tg?.initData) return new Promise((ok, no) => {
    const t = setTimeout(() => no(new Error('timeout')), 15000);
    tg.Serverless.call('sync', input, (err, res) => { clearTimeout(t); err ? no(err) : ok(res); });
  });
  return fetch('/api/sync', { method: 'POST', body: JSON.stringify(input) }) // local dev server only
    .then(async (r) => r.ok ? r.json() : Promise.reject({ status: r.status, parameters: { code: await r.text() } }));
}
async function poll() {
  clearTimeout(timer);
  if (busy) return;
  busy = true;
  const change = pending, batch = net.out.slice(0, 60);
  pending = {}; flight = change;
  const sent = performance.now();
  let res;
  try { res = await call({ room, sess, after, out: batch, ...change }); } catch (e) {
    flight = {}; fails++;
    console.warn('sync failed', e?.status, e?.type, e?.message);
    // Refused changes would be refused again, so only network and server trouble is retried.
    if (!(e?.status >= 400 && e.status < 429)) pending = { ...change, ...pending };
    const code = e?.parameters?.code;
    if (SAY[code]) note = SAY[code]; else if (fails > 2) note = `Connection trouble (${e?.status || e?.message || 'network'}). Trying again.`;
  }
  if (res) {
    const ms = performance.now() - sent;
    lag = Math.round(lag === null ? ms : lag * .7 + ms * .3);
    if (fails > 2) note = '';
    fails = 0;
    net.out.splice(0, batch.length);
    for (const m of res.msgs) after = m.id;
    state = res; flight = {};
    if (res.denied) note = SAY[res.denied] ?? res.denied; else if (Object.keys(change).length) note = '';
    await net.update(res.me, others(), res.msgs).catch(console.warn);
    if (res.match && !inMatch) beginMatch(res.match);
  }
  busy = false;
  render();
  // Back off after failures; poll fast only while someone is still connecting.
  timer = setTimeout(poll, fails ? Math.min(8000, 1000 * 2 ** (fails - 1)) : Object.keys(pending).length ? 50 : state && net.settled(others()) ? 2500 : 1000);
}
const others = () => state.players.map((p) => p.id).filter((id) => id !== state.me);
const amHost = () => state.host === state.me;
const mine = () => ({ ...state.players.find((p) => p.id === state.me), ...flight.slot, ...pending.slot });
const rules = () => pending.settings ?? flight.settings ?? state.settings;

function setSlot(patch) {
  const { army, start, team, ready } = { ...mine(), ready: false, ...patch };
  pending.slot = { army, start, team, ready };
  render(); kick();
}
const kick = () => { if (!fails) poll(); };
function setRules(patch) { pending.settings = { ...rules(), ...patch }; render(); kick(); }
const setAi = (i, patch) => setRules({ ai: rules().ai.map((a, k) => k === i ? { ...a, ...patch } : a) });

/** Who the next tap on a free spot places: the host first, then each computer player in order. 'me' or a computer's index. */
function nextToPlace() {
  if (target !== null) return target;
  if (!amHost() || mine().start < 0) return 'me';
  const i = rules().ai.findIndex((a) => a.start < 0);
  return i < 0 ? 'me' : i;
}

// ---- lobby
const label = (army) => army ? FACTIONS[army].name : 'Random army';
function picture(army) {
  if (!army) return '?';
  const img = el('img', { src: `commanders/${army}.webp`, alt: '' });
  img.onerror = () => img.replaceWith(label(army)[0]);
  return img;
}
function avatar(p) {
  if (!p.photo) return null;
  const img = el('img', { className: 'avatar', src: p.photo, alt: '', referrerPolicy: 'no-referrer' });
  img.onerror = () => img.remove();
  return img;
}
const choice = (value, options, onchange, disabled, name) => {
  const s = el('select', { disabled, ariaLabel: name, onchange: () => onchange(s.value) }, ...options.map(([v, t]) => el('option', { value: v, textContent: t })));
  s.value = value;
  return s;
};
function showMap(canvas, id) {
  drawPreview(canvas, id);
  const img = new Image();
  img.onload = () => { if (canvas.id !== 'mini' || shownMap === id) canvas.getContext('2d').drawImage(img, 0, 0, canvas.width, canvas.height); };
  img.src = `maps/${id}.webp`;
}
let drawn = '';
function render() {
  $('status').textContent = note;
  if (!state || inMatch) return;
  const s = rules(), host = amHost();
  const list = state.players.map((p) => p.id === state.me ? { ...p, ...mine() } : p).concat(s.ai.map((a, i) => ({ ...a, ai: i, id: 'ai-' + i, ready: true, name: 'Computer' })));
  const block = startBlocker(s, state.players, state.host), me = mine();
  $('go').disabled = host && !!block;
  $('go').textContent = host ? 'Start' : me.ready ? 'Cancel ready' : 'Ready';
  if (!note) $('status').textContent = host ? SAY[block] ?? 'Everyone is ready.' : me.ready ? 'Waiting for the host to start.' : 'Pick an army and a spot, then press Ready.';

  const view = list.map((p) => ({ ...p, link: p.ai === undefined && p.id !== state.me ? net.status(p.id) : null }));
  const next = nextToPlace(), waiting = next !== 'me' || me.start < 0;
  for (const p of view) if (p.link?.up) { const e = document.querySelector(`[data-ping="${p.id}"]`); if (e) e.textContent = `${p.link.ms ?? '…'} ms`; }
  const key = JSON.stringify([view, s, state.host, next], (k, v) => k === 'ms' ? undefined : v); // pings alone must not redraw the rows
  if (key === drawn || document.activeElement?.matches('#rows select:focus')) return; // don't close an open menu
  drawn = key;

  $('rows').replaceChildren(...view.map((p) => {
    const self = p.id === state.me, ai = p.ai !== undefined, edit = self || (ai && host);
    const face = el('button', { className: 'face', disabled: !edit, ariaLabel: `Army: ${label(p.army)}`, onclick: () => pickArmy(p) }, picture(p.army));
    const ping = p.link?.up && el('span', { className: 'ok', textContent: `${p.link.ms ?? '…'} ms` });
    if (ping) ping.dataset.ping = p.id;
    const link = self ? 'You' : ai ? null : p.link.up ? ping : el('span', { className: p.link.failed ? 'bad' : '', textContent: p.link.failed ? 'No direct link, retrying' : 'Connecting' });
    const info = el('small', {}, label(p.army), link && ' · ', link, p.id === state.host ? ' · Host' : null);
    const team = choice(p.team, [[0, 'No team'], [1, 'Team 1'], [2, 'Team 2'], [3, 'Team 3']], (v) => self ? setSlot({ team: +v }) : setAi(p.ai, { team: +v }), !edit, `Team of ${p.name}`);
    const last = ai && host ? choice(p.level, [...AI_LEVELS.map((l) => [l, l[0].toUpperCase() + l.slice(1)]), ['remove', 'Remove']],
      (v) => { if (v === 'remove') { target = null; setRules({ ai: rules().ai.filter((_, k) => k !== p.ai) }); } else setAi(p.ai, { level: v }); }, false, 'Computer level') : el('span', { textContent: ai ? p.level : '' });
    const li = el('li', { className: waiting && (self ? next === 'me' : ai && next === p.ai) ? 'target' : '' }, el('span', { className: 'lamp' + (p.ready || p.id === state.host ? ' on' : ''), title: p.ready ? 'Ready' : 'Not ready' }), face, el('div', { className: 'who' }, el('b', {}, avatar(p), p.name), info), team, last);
    if (p.army) li.style.setProperty('--army', FACTIONS[p.army].color);
    if (ai && host) li.querySelector('.who').onclick = () => { target = target === p.ai ? null : p.ai; render(); };
    return li;
  }));

  const map = MAPS.find((m) => m.id === s.map);
  if (shownMap !== s.map) { shownMap = s.map; showMap($('mini'), s.map); battle.load(s.map, map.starts.map((_, i) => ({ army: ARMIES[i % 6], start: i }))); }
  $('mapname').textContent = `${map.name}, ${map.starts.length} players`;
  $('hint').textContent = !waiting ? 'Everyone is placed. Tap your number to free it.' : next === 'me' ? 'Tap a spot to choose where you start.' : `Now tap a spot for computer player ${state.players.length + next + 1}.`;
  $('spots').replaceChildren(...map.starts.map(([x, z], i) => {
    const row = view.findIndex((p) => p.start === i), p = view[row], own = p && (p.id === state.me || (p.ai !== undefined && host));
    const b = el('button', { className: 'spot' + (p ? ' taken' : '') + (p?.id === state.me ? ' me' : ''), textContent: p ? row + 1 : '', disabled: !!p && !own, ariaLabel: p ? `Spot of ${p.name}` : `Free spot ${i + 1}` });
    b.style.left = (x / map.size + .5) * 100 + '%'; b.style.top = (z / map.size + .5) * 100 + '%';
    b.style.setProperty('--army', p?.army ? FACTIONS[p.army].color : '#59604f');
    b.onclick = () => {
      if (p) return p.id === state.me ? setSlot({ start: -1 }) : setAi(p.ai, { start: -1 });
      const who = nextToPlace(); target = null;
      who === 'me' ? setSlot({ start: i }) : setAi(who, { start: i });
    };
    return b;
  }));
  $('cash').value = s.cash; $('super').checked = s.superweapons;
  for (const id of ['cash', 'super']) $(id).disabled = !host;
  $('changemap').hidden = !host;
  $('addai').hidden = !host || list.length >= MAX_PLAYERS;
}

function pickArmy(p) {
  $('cards').replaceChildren(...[null, ...ARMIES].map((a) => {
    const c = a && COMMANDERS[a], card = el('button', { className: 'card', ariaPressed: String(p.army === a) }, el('div', { className: 'pic' }, picture(a)),
      el('span', { textContent: label(a) }), el('small', { textContent: c ? [c.name, c.line].filter(Boolean).join('. ') : 'Decided when the match starts.' }));
    if (a) card.style.setProperty('--army', FACTIONS[a].color);
    card.onclick = () => { $('armies').close(); p.ai === undefined ? setSlot({ army: a }) : setAi(p.ai, { army: a }); };
    return card;
  }));
  $('armies').showModal();
}
$('changemap').onclick = () => {
  $('mapcards').replaceChildren(...MAPS.filter((m) => MAP_PLAYERS[m.id]).map((m) => {
    const c = el('canvas', { width: 320, height: 320 }); showMap(c, m.id);
    return el('button', { className: 'card', ariaPressed: String(m.id === rules().map), onclick: () => { $('maps').close(); setRules({ map: m.id, ai: rules().ai.map((a) => ({ ...a, start: -1 })) }); } },
      c, el('span', { textContent: m.name }), el('small', { textContent: `${m.starts.length} players` }));
  }));
  $('maps').showModal();
};
for (const b of document.querySelectorAll('.close')) b.onclick = () => b.closest('dialog').close();
$('addai').onclick = () => setRules({ ai: [...rules().ai, { level: 'medium', army: null, start: -1, team: 0 }] });
$('cash').append(...CASH.map((c) => el('option', { value: c, textContent: '$' + c.toLocaleString('en') })));
$('cash').onchange = () => setRules({ cash: +$('cash').value });
$('super').onchange = () => setRules({ superweapons: $('super').checked });
$('go').onclick = () => { if (amHost()) { pending.start = true; kick(); } else setSlot({ ready: !mine().ready }); };
$('invite').onclick = async () => {
  if (tg?.initData) return tg.openTelegramLink(`https://t.me/share/url?url=${encodeURIComponent(`https://t.me/${BOT}?startapp=${room}`)}`);
  await navigator.clipboard.writeText(`${location.origin}/?room=${room}`); note = 'Invite link copied.'; render();
};

// ---- match view
function showPing() {
  const peers = state ? others().map((id) => net.status(id)).filter((l) => l.up && l.ms !== null).map((l) => l.ms) : [];
  const worst = peers.length ? Math.max(...peers) : null;
  for (const e of document.querySelectorAll('.ping')) {
    e.textContent = `Server ${lag ?? '…'} ms` + (worst === null ? '' : `, players ${worst} ms`);
    e.dataset.level = fails > 2 || (worst ?? lag) > 400 ? 'bad' : (worst ?? lag) > 200 ? 'mid' : 'ok';
  }
}
function beginMatch(match) {
  inMatch = true;
  for (const d of document.querySelectorAll('dialog[open]')) d.close();
  battle.load(match.map, match.players);
  const spot = match.players.find((p) => p.id === state.me)?.start ?? 0;
  battle.enter(MAPS.find((m) => m.id === match.map).starts[spot]);
  $('lobby').hidden = true; $('hud').hidden = false;
  lockWhenWide();
}
const lockWhenWide = () => { if (inMatch && tg?.initData && tg.isVersionAtLeast('8.0') && innerWidth > innerHeight) tg.lockOrientation(); };
addEventListener('resize', lockWhenWide);
setInterval(() => { const s = battle.stats(); $('fps').textContent = `${s.fps} FPS, ${s.units} units`; showPing(); if (!inMatch && state) render(); }, 1000);
$('leave').onclick = () => tg?.initData ? tg.close() : location.assign('/');
for (const b of document.querySelectorAll('.full')) b.onclick = () => {
  if (tg?.initData && tg.isVersionAtLeast('8.0')) tg.isFullscreen ? tg.exitFullscreen() : tg.requestFullscreen();
  else document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen?.();
};

$('room').textContent = room;
tg?.ready(); tg?.expand();
if (tg?.isVersionAtLeast('7.7')) tg.disableVerticalSwipes();
poll();
