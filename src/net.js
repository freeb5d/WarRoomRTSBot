// WebRTC mesh. Signals travel through the sync endpoint; everything else goes device to device.
const ICE = [{ urls: ['stun:stun.cloudflare.com:3478', 'stun:stun.l.google.com:19302'] }];
const id6 = () => Math.random().toString(36).slice(2, 8);

export function createNet() {
  const links = new Map(); // peer id -> link
  const out = [];          // signals waiting for the next poll
  const send = (to, msg) => out.push({ to, data: JSON.stringify(msg) });

  function open(id, gen) {
    const old = links.get(id);
    old?.pc.close();
    const pc = new RTCPeerConnection({ iceServers: ICE });
    const l = { gen, pc, ch: null, rtts: [], since: Date.now(), tries: (old?.tries ?? 0) + 1 };
    links.set(id, l);
    pc.onicecandidate = (e) => e.candidate && send(id, { gen, ice: e.candidate });
    pc.ondatachannel = (e) => wire(l, e.channel);
    return l;
  }
  function wire(l, ch) {
    l.ch = ch;
    ch.onmessage = (e) => {
      const [kind, t] = String(e.data).split(':');
      if (kind === 'p') return void (ch.readyState === 'open' && ch.send('r:' + t));
      l.rtts.push(performance.now() - Number(t));
      if (l.rtts.length > 50) l.rtts.shift();
    };
  }
  async function offer(id) {
    const l = open(id, id6());
    wire(l, l.pc.createDataChannel('game'));
    await l.pc.setLocalDescription(await l.pc.createOffer());
    send(id, { gen: l.gen, sdp: l.pc.localDescription });
  }
  async function receive(from, m) {
    let l = links.get(from);
    if (m.sdp?.type === 'offer') {
      if (l?.gen === m.gen) return; // duplicate delivery after a retried poll
      l = open(from, m.gen);
      await l.pc.setRemoteDescription(m.sdp);
      await l.pc.setLocalDescription(await l.pc.createAnswer());
      send(from, { gen: l.gen, sdp: l.pc.localDescription });
    } else if (l?.gen === m.gen) {
      if (m.sdp) { if (l.pc.signalingState === 'have-local-offer') await l.pc.setRemoteDescription(m.sdp); }
      else if (m.ice) await l.pc.addIceCandidate(m.ice);
    }
  }
  const up = (l) => l?.ch?.readyState === 'open' && l.pc.connectionState === 'connected';

  setInterval(() => { // 5 per second, the planned game tick
    for (const l of links.values()) if (up(l)) l.ch.send('p:' + performance.now());
  }, 200);

  return {
    out,
    /** Call after every poll with my id, the other players' ids and the signals received. */
    async update(me, ids, msgs) {
      for (const m of msgs) if (ids.includes(m.from)) await receive(m.from, JSON.parse(m.data)).catch(console.warn);
      for (const [id, l] of links) if (!ids.includes(id) && !up(l)) { l.pc.close(); links.delete(id); }
      for (const id of ids) {
        const l = links.get(id);
        if (me < id && (!l || (!up(l) && Date.now() - l.since > 25000))) await offer(id); // one side of each pair offers
      }
    },
    settled: (ids) => ids.every((id) => up(links.get(id))),
    /** { up, ms, failed } for a player row */
    status(id) {
      const l = links.get(id);
      return { up: !!up(l), ms: l?.rtts.length ? Math.round(l.rtts.reduce((a, x) => a + x, 0) / l.rtts.length) : null, failed: !up(l) && (l?.tries ?? 0) > 1 };
    },
  };
}
