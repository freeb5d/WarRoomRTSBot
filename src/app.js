const tg = window.Telegram?.WebApp;
const BOT = 'WarRoomRTSBot';
const ICE = [{ urls: ['stun:stun.cloudflare.com:3478', 'stun:stun.l.google.com:19302'] }];
const $ = (id) => document.getElementById(id);
const rand = (n, chars) => Array.from(crypto.getRandomValues(new Uint8Array(n)), (b) => chars[b % chars.length]).join('');

const wanted = new URLSearchParams(location.search).get('room') || tg?.initDataUnsafe?.start_param || '';
const room = /^[A-Z0-9]{8}$/.test(wanted) ? wanted : rand(8, 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789');
const sess = rand(8, 'abcdefghijklmnopqrstuvwxyz234567');
const links = new Map(); // peer id -> link
let me = '', after = 0, out = [];

$('room').textContent = room;
tg?.ready(); tg?.expand();
if (tg?.isVersionAtLeast('7.7')) tg.disableVerticalSwipes();
$('full').onclick = () => {
  if (tg?.initData && tg.isVersionAtLeast('8.0')) tg.isFullscreen ? tg.exitFullscreen() : tg.requestFullscreen();
  else document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen?.();
};
$('invite').onclick = () => {
  const link = `https://t.me/${BOT}?start=${room}`;
  if (tg?.initData) tg.openTelegramLink(`https://t.me/share/url?url=${encodeURIComponent(link)}`);
  else navigator.clipboard.writeText(`${location.origin}/?room=${room}`);
};

function call(input) {
  if (tg?.initData) return new Promise((ok, no) => {
    const t = setTimeout(() => no(new Error('timeout')), 15000);
    tg.Serverless.call('sync', input, (err, res) => { clearTimeout(t); err ? no(err) : ok(res); });
  });
  return fetch('/api/sync', { method: 'POST', body: JSON.stringify(input) }) // local dev server only
    .then((r) => r.ok ? r.json() : Promise.reject(new Error('HTTP ' + r.status)));
}

const send = (to, msg) => out.push({ to, data: JSON.stringify(msg) });

function open(id, name, gen) {
  const old = links.get(id);
  old?.pc.close();
  const pc = new RTCPeerConnection({ iceServers: ICE });
  const l = { id, name, gen, pc, ch: null, rtts: [], sent: 0, got: 0, via: '', since: Date.now(), tries: (old?.tries ?? 0) + 1 };
  links.set(id, l);
  pc.onicecandidate = (e) => e.candidate && send(id, { gen, ice: e.candidate });
  pc.ondatachannel = (e) => wire(l, e.channel);
  return l;
}

function wire(l, ch) {
  l.ch = ch;
  ch.onmessage = (e) => {
    const [kind, t] = e.data.split(':');
    if (kind === 'p') return void (ch.readyState === 'open' && ch.send('r:' + t));
    l.got++; l.rtts.push(performance.now() - Number(t));
    if (l.rtts.length > 100) l.rtts.shift();
  };
}

async function offer(id, name) {
  const l = open(id, name, rand(6, 'abcdefghijklmnopqrstuvwxyz'));
  wire(l, l.pc.createDataChannel('game'));
  await l.pc.setLocalDescription(await l.pc.createOffer());
  send(id, { gen: l.gen, sdp: l.pc.localDescription });
}

async function receive(from, name, m) {
  let l = links.get(from);
  if (m.sdp?.type === 'offer') {
    if (l?.gen === m.gen) return; // duplicate delivery after a retried poll
    l = open(from, name, m.gen);
    await l.pc.setRemoteDescription(m.sdp);
    await l.pc.setLocalDescription(await l.pc.createAnswer());
    send(from, { gen: l.gen, sdp: l.pc.localDescription });
  } else if (l?.gen === m.gen) {
    if (m.sdp) { if (l.pc.signalingState === 'have-local-offer') await l.pc.setRemoteDescription(m.sdp); }
    else if (m.ice) await l.pc.addIceCandidate(m.ice);
  }
}

const connected = (l) => l.ch?.readyState === 'open' && l.pc.connectionState === 'connected';

async function poll() {
  const batch = out.slice(0, 60);
  try {
    const res = await call({ room, sess, after, out: batch });
    out = out.slice(batch.length);
    me = res.me;
    const names = new Map(res.peers.map((p) => [p.id, p.name]));
    for (const m of res.msgs) {
      after = m.id;
      if (names.has(m.from)) await receive(m.from, names.get(m.from), JSON.parse(m.data)).catch(console.warn);
    }
    for (const [id, l] of links) if (!names.has(id) && !connected(l)) { l.pc.close(); links.delete(id); }
    for (const [id, name] of names) {
      const l = links.get(id);
      const stuck = l && !connected(l) && Date.now() - l.since > 25000;
      if (me < id && (!l || stuck)) await offer(id, name); // exactly one side of each pair offers
    }
    $('status').textContent = names.size ? '' : 'منتظر بازیکن‌های دیگه. این صفحه رو باز نگه دار.';
  } catch (e) {
    $('status').textContent = e.parameters?.code === 'ROOM_FULL' ? 'اتاق پره (۶ نفر).' : 'ارتباط با سرورلس قطع شد، دوباره تلاش می‌کنم. ' + (e.message ?? '');
  }
  const settled = links.size && [...links.values()].every(connected);
  setTimeout(poll, settled ? 4000 : 1000);
}

setInterval(() => { // 5 per second, the planned game tick
  for (const l of links.values()) if (connected(l)) { l.sent++; l.ch.send('p:' + performance.now()); }
}, 200);

setInterval(async () => {
  const items = [];
  for (const l of links.values()) {
    const li = document.createElement('li'), b = document.createElement('b'), s = document.createElement('small');
    if (connected(l)) {
      const stats = await l.pc.getStats();
      for (const r of stats.values()) if (r.type === 'transport' && r.selectedCandidatePairId) {
        const p = stats.get(r.selectedCandidatePairId);
        l.via = `${stats.get(p?.localCandidateId)?.candidateType} / ${stats.get(p?.remoteCandidateId)?.candidateType}`;
      }
      const avg = l.rtts.reduce((a, x) => a + x, 0) / (l.rtts.length || 1);
      b.className = 'ok'; b.textContent = `وصل، ${Math.round(avg)} میلی‌ثانیه`;
      s.textContent = `بدترین: ${Math.round(Math.max(0, ...l.rtts))} ms | پیام: ${l.got} از ${l.sent} | تلاش: ${l.tries} | ${l.via}`;
    } else {
      b.className = l.tries > 1 ? 'bad' : 'wait';
      b.textContent = l.tries > 1 ? 'وصل نشد، تلاش دوباره' : 'در حال اتصال…';
      s.textContent = `تلاش: ${l.tries} | ${l.pc.iceConnectionState}`;
    }
    li.append(l.name + ': ', b, s); items.push(li);
  }
  $('list').replaceChildren(...items);
}, 1000);

poll();
