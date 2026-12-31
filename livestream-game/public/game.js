// Runs the show: tells the story, opens the votes, moves the lift, and starts again for ever.
import { FLOORS, ENDINGS, RIDE, ASK, AGAIN, WHO, allLines } from './story.js';
import { Engine } from './engine.js';
import { DEFS, ROOMS, TAPE, GIFTS, lift, lampRow, facadeRow, balcony, ending } from './art.js';

const $ = (id) => document.getElementById(id);
const query = new URLSearchParams(location.search);
const local = /^(localhost|127\.0\.0\.1)$/.test(location.hostname);
const engine = new Engine(FLOORS);
const settings = { gifts: ['Rose', 'Ice Cream Cone'], seconds: 40 };
const st = { on: false, speed: 1, open: false, age: 0, held: 'parcel', taken: null, result: null, floorNum: 1 };
document.body.classList.toggle('demo', !local);
$('gift1').innerHTML = $('gift2').innerHTML = Object.keys(GIFTS).map((g) => `<option>${g}</option>`).join('');
$('gift2').value = 'Ice Cream Cone';

// --- time ---
const tick = () => new Promise((r) => { const t = setTimeout(r, 60); requestAnimationFrame(() => { clearTimeout(t); setTimeout(r, 0); }); });
async function run(ms, step = () => {}) { // `step` gets 0..1; the speed may change on the way
  let done = 0; let last = performance.now();
  while (done < ms) { await tick(); const now = performance.now(); done += Math.min(now - last, 1000) * st.speed; last = now; step(Math.min(1, done / ms)); }
}
const wait = (ms) => run(ms);

// --- sound: recorded voices, and small sounds made on the spot ---
let ac; let master;
function wake() {
  try { ac ??= new AudioContext(); if (!master) { master = ac.createGain(); master.connect(ac.destination); } ac.resume(); master.gain.value = $('sound').checked ? 1 : 0; } catch { /* no sound here */ }
}
function note(f, at = 0, len = 0.25, vol = 0.12, type = 'triangle') {
  if (!ac || !$('sound').checked || document.hidden) return;
  const o = ac.createOscillator(); const g = ac.createGain(); const t = ac.currentTime + at;
  o.type = type; o.frequency.value = f; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + 0.012); g.gain.exponentialRampToValueAtTime(0.0005, t + len);
  o.connect(g).connect(master); o.start(t); o.stop(t + len + 0.05);
}
const sfx = { ding: () => { note(880, 0, 0.7); note(660, 0.22, 0.9); }, coin: () => { note(988, 0, 0.1, 0.07, 'square'); note(1319, 0.07, 0.25, 0.07, 'square'); }, tock: () => note(420, 0, 0.07, 0.1, 'square'), win: () => [523, 659, 784, 1047].forEach((f, i) => note(f, i * 0.1, 0.4)), dark: () => { note(196, 0, 0.9, 0.16); note(147, 0.18, 1.2, 0.16); } };
function hum() { if (!ac) return () => {}; const o = ac.createOscillator(); const g = ac.createGain(); o.type = 'sawtooth'; o.frequency.value = 55; const f = ac.createBiquadFilter(); f.frequency.value = 180; g.gain.value = 0.05; o.connect(f).connect(g).connect(master); o.start(); return () => { g.gain.setTargetAtTime(0, ac.currentTime, 0.2); o.stop(ac.currentTime + 1); }; }
const TUNE = [262, 330, 392, 440, 392, 330, 294, 349, 440, 523, 440, 349]; let beat = 0;
setInterval(() => { if (!st.on || (engine.current.mute && st.open)) return; const f = TUNE[beat % 12]; if (beat % 7 !== 3) note(f / 2, 0, 1.6, 0.022, 'sine'); if (beat % 4 === 0) note(f / 4, 0, 2.6, 0.03, 'sine'); beat++; }, 620);

const clips = new Map();
function clip(id) { if (!clips.has(id)) { const a = new Audio(`voice/${id}.mp3`); a.preload = 'auto'; clips.set(id, a); } return clips.get(id); }
let speaking = null;
function speak(id, guess) { // resolves when the voice ends, or after a reading time if there is no voice
  return new Promise((resolve) => {
    if (st.speed > 1) { wait(guess).then(resolve); return; }
    const a = clip(id); speaking = a; a.muted = !$('sound').checked; a.currentTime = 0;
    let over = false; const end = () => { if (!over) { over = true; a.onended = a.onerror = null; resolve(); } };
    const byReading = () => wait(guess).then(end);
    a.onended = end; a.onerror = byReading;
    a.play().catch(byReading);
    wait(guess * 2 + 4000).then(end); // never hang on a broken file
  });
}

async function say(line, { mute = false } = {}) {
  const [id, who, text] = line;
  const nameless = engine.nameless && who === 'T' && !st.final;
  $('line').className = `${text.length > 92 ? 'long' : ''} ${mute ? 'mute' : ''}`;
  $('who').textContent = nameless ? 'Курьер' : who === 'D' && mute ? 'Лифт' : WHO[who]; $('text').textContent = text;
  if (!mute) document.querySelectorAll(`[data-who="${who}"]`).forEach((n) => n.classList.add('talk'));
  const guess = 1300 + text.length * 62;
  if (mute) await wait(guess); else await speak(id, guess);
  document.querySelectorAll('.talk').forEach((n) => n.classList.remove('talk'));
  await wait(350);
}
const hush = () => { $('who').textContent = ''; $('text').textContent = ''; };

// --- picture ---
$('art').innerHTML = `${DEFS}<rect width="1080" height="1920" fill="url(#sky)"/><g id="up"></g><g clip-path="url(#cut)"><g id="shaft"></g></g><rect x="28" y="404" width="1024" height="24" fill="#33415C"/><g id="lift"></g><rect x="60" y="1074" width="960" height="356" fill="#E0D6C1"/><g id="votes"></g><g clip-path="url(#low)"><g id="rows"></g></g><path d="M60 1664H1020" stroke="#F2C063" stroke-width="7"/><rect width="1080" height="452" fill="url(#top)"/><g id="end"></g>`;
const fit = () => { $('stage').style.transform = `scale(${$('frame').clientWidth / 1080})`; };
new ResizeObserver(fit).observe($('frame')); fit();
const fmt = (n) => Math.round(n).toLocaleString('ru-RU').replace(/\s/g, ' ');

$('up').innerHTML = facadeRow(30, [], true, 'u1') + facadeRow(266, [], true, 'u2');
const drawHead = () => { const f = engine.current; $('title').textContent = `Этаж ${fmt(f.num)}`; $('rule').textContent = f.rule; };
const roomNow = () => ROOMS[engine.current.id]({ age: st.age, taken: st.taken, names: engine.residents() });
const drawRoom = () => { $('shaft').innerHTML = roomNow(); };
const drawLift = () => { $('lift').innerHTML = `<g class="${st.open ? 'open' : ''}" id="cab">${lift({ floor: fmt(st.floorNum), lamps: engine.lamps, help: engine.help, held: st.held, battery: engine.battery })}</g>`; };
const doors = async (open) => { if (st.open === open) return; st.open = open; void $('cab').getBoundingClientRect(); $('cab').classList.toggle('open', open); if (open) sfx.ding(); await wait(950); };
let under = { names: [], lit: true };
const drawRows = () => { $('rows').removeAttribute('transform'); $('rows').innerHTML = facadeRow(1462, engine.awake.map((r) => r.name), true, 'a' + engine.floor) + facadeRow(1698, under.names, under.lit, under.seed ?? 'z'); };
const drawVotes = () => {
  const t = engine.tally(); const r = st.result; const f = engine.current;
  $('votes').innerHTML = [0, 1].map((i) => balcony(i, { open: engine.voting, label: engine.voting || r ? f.options[i].label : 'Скоро выбор', gift: settings.gifts[i], coins: (r ?? t).coins[i], votes: (r ?? t).votes[i], fans: r ? r.fans[i] : t.fans[i], won: r && r.side === i, lost: r && r.side !== i })).join('');
};
const drawLamps = () => { const g = $('lamps'); if (g) g.innerHTML = lampRow(engine.lamps); };
let dirty = new Set(); const mark = (...f) => f.forEach((x) => dirty.add(x));
setInterval(() => { if (st.final) dirty.clear(); if (!dirty.size) return; const d = dirty; dirty = new Set(); if (d.has('rows') && st.riding) { dirty.add('rows'); d.delete('rows'); } for (const f of d) ({ rows: drawRows, votes: drawVotes, lamps: drawLamps })[f](); }, 150);

const lastToast = {};
function toast(cls, text) {
  const now = Date.now(); if (now - (lastToast[cls] ?? 0) < 350) return; lastToast[cls] = now;
  const n = document.createElement('div'); n.className = `toast ${cls}`; n.textContent = text; $('toasts').append(n); setTimeout(() => n.remove(), 2400);
  while ($('toasts').children.length > 6) $('toasts').firstChild.remove();
}

// --- what comes from viewers ---
export function receive(e) {
  if (e.t === 'gift') {
    const r = engine.gift(e.id, e.name, e.gift, e.coins, e.count); if (!r.total) return;
    sfx.coin(); $('status').textContent = `Последний подарок: ${e.gift}, ${r.total}`;
    if (r.side === null) toast('sn', `${r.nick} зажигает свет`); else toast(`s${r.side}`, `${r.nick} +${r.total}`);
    mark('votes', 'rows', 'lamps');
  } else if (e.t === 'comment') { const r = engine.comment(e.id, e.name, e.text); mark('rows'); if (r.side !== null) mark('votes'); }
  else if (e.t === 'like') engine.like(e.count);
  else if (e.t === 'join' && engine.awake.length + engine.waiting.length < 5) { engine.join(e.id, e.name); mark('rows'); }
}

// --- the show ---
async function vote() {
  await say(ASK[engine.floor % 2]);
  engine.openVote(); st.result = null; drawVotes(); $('timer').hidden = false; sfx.ding();
  let shown = -1; const total = settings.seconds;
  await run(total * 1000, (p) => { const left = Math.ceil(total * (1 - p)); $('arc').style.strokeDashoffset = 100 * p; if (left === shown) return; shown = left; $('sec').textContent = left; $('timer').classList.toggle('hurry', left <= 5); if (left <= 5 && left) sfx.tock(); });
  $('timer').hidden = true;
  const { fans } = engine.tally(); st.result = { ...engine.closeVote(), fans }; drawVotes(); sfx.win();
  const o = engine.current.options[st.result.side];
  $('line').className = ''; $('who').textContent = { gifts: 'Решили подарки', chat: 'Решил чат', first: 'Поровну, но эти были первыми', nobody: 'Все молчат, курьер решил сам' }[st.result.by]; $('text').textContent = o.label;
  await wait(2200);
  return st.result.side;
}

async function ride(n) {
  await doors(false);
  st.result = null; st.age = 0; st.taken = null; const old = $('shaft').innerHTML; const from = engine.current.num; const beforeNames = engine.awake.map((r) => r.name); const seed = 'a' + engine.floor;
  const { dark } = engine.ride(); st.riding = true; drawVotes(); drawHead(); $('title').textContent = 'Едем выше'; $('rule').textContent = dark ? 'Внизу гаснет свет' : 'Свет на месте';
  $('shaft').innerHTML = `${old}${[0, 1, 2].map((i) => facadeRow(438 - 236 * i - 236, [], true, `p${n}${i}`)).join('')}<g transform="translate(0 -1272)">${roomNow()}</g>`;
  if (dark) $('rows').innerHTML = facadeRow(1226, engine.awake.map((r) => r.name), true, 'a' + engine.floor) + facadeRow(1462, beforeNames, false, seed) + facadeRow(1698, under.names, under.lit, under.seed ?? 'z');
  const stop = hum(); if (dark) sfx.dark(); drawLamps(); engine.takeLikes(); const to = engine.current.num; let boost = 0;
  const move = run(9000, (p) => {
    boost = Math.min(1, boost + engine.takeLikes() / 400); const q = Math.min(1, p * (1 + boost)); const k = q < 0.5 ? 4 * q ** 3 : 1 - (-2 * q + 2) ** 3 / 2;
    $('shaft').setAttribute('transform', `translate(0 ${1272 * k})`); if (dark) $('rows').setAttribute('transform', `translate(0 ${236 * k})`);
    $('count').textContent = fmt(from + (to - from) * k);
  });
  await Promise.all([move, say(RIDE[n % 3])]);
  stop(); if (dark) under = { names: beforeNames, lit: false, seed }; st.floorNum = to; st.riding = false;
  $('shaft').removeAttribute('transform'); hush(); drawHead(); drawRoom(); drawLift(); drawRows();
}

function applyFx(fx) { if (!fx) return; if (fx.age !== undefined) { st.age = fx.age; drawRoom(); } if (fx.plate) { st.held = 'plate'; drawLift(); } }

async function floor() {
  const f = engine.current; drawHead(); drawVotes();
  await doors(true); await wait(500);
  for (const l of f.intro) { applyFx(l[4]); await say(l, { mute: f.mute }); if (l[0] === 'f3c') $('tape').innerHTML = TAPE; }
  const side = await vote(); const o = f.options[side]; const end = engine.choose(side);
  if (o.kind === 'help') { st.taken = o.who; drawRoom(); drawLift(); } else if (o.battery) { st.taken = 'battery'; drawLift(); }
  for (const l of o.out) await say(l);
  return end;
}

async function finale(kind, startFloor) {
  const e = ENDINGS[kind]; const stats = readStats(); stats[kind] = (stats[kind] ?? 0) + 1; try { localStorage.setItem('last-floor', JSON.stringify(stats)); } catch { /* fine */ }
  st.final = true; $('head').hidden = true; $('timer').hidden = true; $('final').hidden = false; $('final').innerHTML = `<h1>${e.title}</h1><p>${e.note}</p>`;
  $('end').innerHTML = ending(kind, { names: engine.residents(), help: engine.help }); if (kind === 'asleep') sfx.dark(); else sfx.win();
  await wait(1500);
  for (const l of e.lines) { const c = l[4]; if (c?.needs && !engine.help.includes(c.needs)) continue; if (c?.without && engine.help.includes(c.without)) continue; await say(l); }
  await wait(1500); hush(); $('line').hidden = true;
  const top = engine.topDonors();
  const list = document.createElement('ol'); const row = (a, b) => { const li = document.createElement('li'); li.append(a); const x = document.createElement('b'); x.textContent = ` ${b}`; li.append(x); list.append(li); };
  if (top.length) row('Спасибо:', top.map((d) => d.name).join(', '));
  row('Дом проснулся:', stats.saved ?? 0); row('Дом уснул:', stats.asleep ?? 0); row('Все дома:', stats.home ?? 0); const left = document.createElement('li'); list.append(left); $('final').append(list);
  $('final').querySelector('p').textContent = 'А что, если бы вы выбрали иначе?';
  await Promise.all([say(AGAIN), run(20000, (p) => { left.textContent = `Новая история через ${Math.ceil(20 * (1 - p))}`; })]);
  $('line').hidden = false; $('final').hidden = true; $('head').hidden = false; $('end').innerHTML = ''; st.final = false; void startFloor;
}
function readStats() { try { return JSON.parse(localStorage.getItem('last-floor')) ?? {}; } catch { return {}; } }

async function show() {
  st.on = true; let first = true;
  for (;;) {
    try {
      if (!first) engine.reset(); first = false;
      Object.assign(st, { open: false, age: 0, held: 'parcel', taken: null, result: null, floorNum: FLOORS[0].num, final: false, riding: false }); under = { names: [], lit: true };
      drawHead(); drawRoom(); drawLift(); drawRows(); drawVotes();
      let end = await floor();
      for (let n = 0; !end; n++) { await ride(n); end = await floor(); }
      await finale(end);
    } catch (err) { console.error('The story stumbled, starting again', err); $('final').hidden = true; $('head').hidden = false; $('line').hidden = false; $('end').innerHTML = ''; $('timer').hidden = true; await new Promise((r) => setTimeout(r, 2000)); }
  }
}

// --- panel ---
function use(c) {
  if (GIFTS[c.gift1]) $('gift1').value = c.gift1; if (GIFTS[c.gift2]) $('gift2').value = c.gift2; if (c.user) $('user').value = c.user;
  if ([...$('seconds').options].some((o) => o.value === String(c.seconds))) $('seconds').value = c.seconds; apply();
}
function apply() { settings.gifts = [$('gift1').value, $('gift2').value]; settings.seconds = Number($('seconds').value); engine.setGifts(settings.gifts.map((g) => [g])); mark('votes'); }
let ws; let begun = false;
function begin() {
  if (settings.gifts[0] === settings.gifts[1]) { $('status').textContent = 'Выберите два разных подарка'; return false; }
  wake(); if (!begun) { begun = true; $('play').remove(); show(); } $('go').textContent = 'Сохранить'; return true;
}
$('setup').onsubmit = (e) => {
  e.preventDefault(); apply(); if (!begin() || !local) return;
  ws?.readyState === 1 && ws.send(JSON.stringify({ t: 'start', user: $('user').value, gift1: settings.gifts[0], gift2: settings.gifts[1], seconds: settings.seconds }));
  if ($('user').value.trim()) document.body.classList.add('live');
};
$('play').onclick = () => { apply(); begin(); };
for (const id of ['gift1', 'gift2', 'seconds']) $(id).onchange = apply;
$('sound').onchange = () => { wake(); if (speaking) speaking.muted = !$('sound').checked; };
addEventListener('keydown', (e) => { if (e.code === 'KeyH' && local && !/INPUT|SELECT/.test(e.target.tagName)) document.body.classList.toggle('live'); });
const FAKE = ['madi_07', 'Лера', 'tim.kz', 'dana', 'oleg_v', 'Айка', 'serik99', 'nastya', 'мирон', 'Әсел', 'kot_boris', 'Rustam', 'vika', 'zhan', 'Полина'];
const pick = (a) => a[Math.floor(Math.random() * a.length)];
const fake = (o) => { const name = pick(FAKE); receive({ id: 'fake-' + name, name, ...o }); };
const DO = { g0: () => fake({ t: 'gift', gift: settings.gifts[0], coins: 1, count: 5 }), g1: () => fake({ t: 'gift', gift: settings.gifts[1], coins: 1, count: 5 }), c0: () => fake({ t: 'comment', text: '1' }), c1: () => fake({ t: 'comment', text: '2' }), other: () => receive({ t: 'gift', id: 'fake-guest' + Math.random(), name: pick(FAKE), gift: 'Perfume', coins: 20, count: 1 }), likes: () => receive({ t: 'like', count: 100 }) };
$('test').onclick = (e) => { const k = e.target.dataset?.do; if (k) DO[k](); };
setInterval(() => { if ($('crowd').checked && begun) { const r = Math.random(); (r < 0.3 ? DO.g0 : r < 0.6 ? DO.g1 : r < 0.75 ? DO.c0 : r < 0.9 ? DO.c1 : DO.likes)(); } }, 1400);
$('skip').onclick = async () => { if (!begun || st.speed > 1) return; const at = [engine.floor, engine.voting, st.final]; st.speed = 14; speaking?.pause(); speaking?.onended?.(); const t0 = Date.now(); while (Date.now() - t0 < 9000 && at[0] === engine.floor && at[1] === engine.voting && at[2] === st.final) await tick(); st.speed = Number(query.get('speed')) || 1; };

function connect() {
  ws = new WebSocket(`ws://${location.host}/live`);
  ws.onmessage = (m) => { const e = JSON.parse(m.data);
    if (e.t === 'config') { use(e.config); if (query.has('live') && begin() && e.config.user) { document.body.classList.add('live'); ws.send(JSON.stringify({ t: 'start', ...e.config })); } }
    else if (e.t === 'status') { $('status').textContent = { on: `Подключено к эфиру @${e.user}`, connecting: 'Подключаюсь к эфиру', waiting: e.note, error: e.note, off: '' }[e.state] ?? ''; if (e.state === 'error') document.body.classList.remove('live'); }
    else if (begun) receive(e); };
  ws.onclose = () => { $('status').textContent = 'Программа игры закрыта. Запустите её снова'; setTimeout(connect, 3000); };
}
if (local) connect();
st.speed = Number(query.get('speed')) || 1;
drawHead(); drawRoom(); drawLift(); drawRows(); drawVotes(); $('who').textContent = 'Подарки зрителей решают всё'; $('text').textContent = 'Нажмите «Начать игру»';
for (const [id] of allLines().slice(0, 6)) clip(id);
if (query.has('test')) window.game = { engine, st, receive, settings, drawRoom, drawLift, drawRows, drawVotes, drawHead, ending, end: $('end') };
