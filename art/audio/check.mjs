// Loads the real src/audio.js with the real files in Chromium and WebKit: node art/audio/check.mjs
import http from 'node:http';
import { readFile, readdir } from 'node:fs/promises';
import * as pw from 'playwright';
const srv = http.createServer(async (q, r) => {
  if (q.url === '/public/t') return r.setHeader('content-type', 'text/html'), r.end('<button style="width:300px;height:200px">tap</button>');
  try { const b = await readFile('.' + q.url); r.setHeader('content-type', q.url.endsWith('.js') ? 'text/javascript' : 'audio/mpeg'); r.end(b); } catch { r.statusCode = 404; r.end('no'); }
}).listen(8123);
const files = (await readdir('public/audio')).filter(f => f.endsWith('.mp3')).map(f => f.slice(0, -4));
let failed = false;
for (const kind of ['chromium', 'webkit']) {
  const browser = await pw[kind].launch(), page = await browser.newPage(), errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  await page.goto('http://localhost:8123/public/t');
  await page.evaluate(async () => {
    window.log = [];
    const start = AudioBufferSourceNode.prototype.start, stop = AudioBufferSourceNode.prototype.stop;
    AudioBufferSourceNode.prototype.start = function (...a) { this.rec = { t: performance.now(), dur: this.buffer.duration, loop: this.loop, from: this.loopStart, to: this.loopEnd }; log.push(this.rec); this.addEventListener('ended', () => this.rec.end ??= performance.now()); return start.apply(this, a); };
    AudioBufferSourceNode.prototype.stop = function (...a) { if (!a[0]) this.rec.end ??= performance.now(); else this.rec.fading = true; return stop.apply(this, a); };
    const mod = await import('/src/audio.js');
    window.a = mod.createAudio();
    a.play('rifle'); a.voice('usa', 'move'); a.music('iran'); a.play('drone').stop(); // before unlock: silent, no throw
    document.querySelector('button').onclick = () => a.unlock();
  });
  await page.click('button');
  const res = await page.evaluate(async files => {
    const out = {}, wait = ms => new Promise(r => setTimeout(r, ms)), src = await (await fetch('/src/audio.js')).text();
    const L = Object.fromEntries([...src.match(/LOOPS = \{[^}]*/)[0].matchAll(/'?([\w-]+)'?: (\d+)/g)].map(m => [m[1], +m[2]]));
    const until = async (f, ms = 15000) => { for (const t = performance.now(); performance.now() - t < ms;) { if (f()) return true; await wait(30); } return false; };
    out.pendingMusicStarts = await until(() => log.some(r => r.loop && r.to === 64.25));
    // every file decodes; seams are compared with the rest of the same loop after real decoding
    const oc = new OfflineAudioContext(1, 1, 44100); out.undecoded = []; out.seams = {};
    for (const f of files) try {
      const b = await oc.decodeAudioData(await (await fetch(`audio/${f}.mp3`)).arrayBuffer());
      if (!L[f]) continue;
      const x = b.getChannelData(0), s = .25 * 44100, e = s + L[f] * 44100, w = 2205; let d = 0, p = 0, inside = 0;
      for (let i = -w; i < w; i++) { d += (x[s + i] - x[e + i]) ** 2; p += x[s + i] ** 2; }   // the audio around both loop points must be the same audio
      for (let i = s + 1; i < e; i++) inside = Math.max(inside, Math.abs(x[i] - x[i - 1]));
      out.seams[f] = { mismatchDb: +(10 * Math.log10(d / p)).toFixed(1), jump: +Math.abs(x[s] - x[e - 1]).toFixed(4), biggestStepInside: +inside.toFixed(4), secondsLeft: +(b.duration - .25 - L[f]).toFixed(3) };
    } catch { out.undecoded.push(f); }
    await wait(500);
    log.length = 0; for (let i = 0; i < 40; i++) a.play('rifle'); await wait(300); out.sameNameCap = log.length;
    await wait(900); log.length = 0; for (const n of ['rifle', 'cannon', 'hmg', 'aa', 'jet', 'rocket', 'collapse', 'alarm']) for (let i = 0; i < 4; i++) a.play(n, { pan: i - 2, volume: .1 });
    await wait(300); out.totalAtOnce = log.filter(r => !r.end).length;
    await wait(5000); log.length = 0; const h = a.play('drone'); await wait(300); h.set({ volume: .2, pan: 1 }); const looped = log[0]?.loop; h.stop(); out.loopStops = looped && !!log[0].end;
    log.length = 0; a.play('nope'); a.voice('nope', 'move'); a.voice('usa', 'nope'); await wait(400); out.missingIsSilent = log.length === 0;
    log.length = 0; for (let i = 0; i < 12; i++) { a.voice('usa', 'select'); await wait(60); } out.voicesStartedWhileBusy = log.length; a.voice('usa', 'alert'); await wait(250); out.alertCutsIn = log.length === 2 && !!log[0].end;
    a.music('usa'); a.music('china'); a.music('russia'); a.music('ukraine'); log.length = 0; await wait(4000); out.rapidMusic = log.filter(r => r.loop).map(r => r.to);
    log.length = 0; a.setMuted(true); a.play('rifle'); a.voice('usa', 'move'); await wait(300); out.mutedSilent = log.length === 0; out.remembered = localStorage.getItem('audio-muted');
    Storage.prototype.setItem = Storage.prototype.getItem = () => { throw new Error('blocked'); }; a.setMuted(false); (await import('/src/audio.js')).createAudio(); a.music(null); a.music(false); await wait(500); out.blockedStorageOk = a.muted === false;
    return out;
  }, files);
  const s = res.seams, ok = res.pendingMusicStarts && !res.undecoded.length && Object.keys(s).length === 9 && Object.values(s).every(v => v.mismatchDb < -15 && v.jump <= v.biggestStepInside && v.secondsLeft > .1)
    && res.sameNameCap === 4 && res.totalAtOnce <= 16 && res.loopStops && res.missingIsSilent && res.voicesStartedWhileBusy === 1 && res.alertCutsIn && res.rapidMusic.length === 1 && res.rapidMusic[0] === 72.25 && res.mutedSilent && res.remembered === '1' && res.blockedStorageOk && !errors.length;
  console.log(kind, ok ? 'PASS' : 'FAIL', JSON.stringify({ ...res, errors }, null, 1)); failed ||= !ok;
  await browser.close();
}
srv.close(); process.exit(failed ? 1 : 0);
