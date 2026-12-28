// The rules, with no drawing and no timers, so they can be tested on their own.
import { cleanName } from './names.js';

export const LAMPS = 8;
export const PER_ROW = 5;
export const HELP_FOR_SECRET = 4;

const norm = (s) => String(s ?? '').trim().toLowerCase();

export class Engine {
  constructor(floors, { gifts = [['Rose'], ['Ice Cream Cone']], coinsPerLamp = 10 } = {}) {
    this.floors = floors;
    this.coinsPerLamp = coinsPerLamp;
    this.setGifts(gifts);
    this.pool = this.emptyPool();
    this.waiting = []; // people who joined and wait for a window
    this.reset();
  }

  setGifts(gifts) { this.gifts = gifts.map((list) => list.map(norm)); }
  emptyPool() { return { coins: [0, 0], fans: [new Map(), new Map()], votes: new Map(), sides: new Map(), firstAt: [0, 0], tick: 0 }; }

  // Starts the story over. Gifts not yet spent on a vote, and waiting viewers, are kept.
  reset() {
    this.floor = 0;
    this.lamps = LAMPS;
    this.help = [];
    this.clues = 0;
    this.battery = false;
    this.nameless = false;
    this.voting = false;
    this.likes = 0;
    this.spark = 0;
    this.awake = [];
    this.asleep = [];
    this.donors = new Map();
    this.fillRow();
  }

  get current() { return this.floors[this.floor]; }

  // --- viewers in the windows ---
  join(id, name) {
    id = String(id);
    const nick = cleanName(name, id);
    if (this.awake.some((r) => r.id === id) || this.waiting.some((r) => r.id === id)) return nick;
    this.asleep = this.asleep.filter((r) => r.id !== id);
    this.waiting.push({ id, name: nick });
    if (this.waiting.length > 200) this.waiting.shift();
    this.fillRow();
    return nick;
  }
  fillRow() { while (this.awake.length < PER_ROW && this.waiting.length) this.awake.push(this.waiting.shift()); }

  // --- what viewers send ---
  comment(id, name, text) {
    id = String(id);
    const nick = this.join(id, name);
    const m = /^\s*([12])(?![\d])/.exec(String(text ?? ''));
    if (!m) return { nick, side: null };
    const side = Number(m[1]) - 1;
    this.pool.sides.set(id, side);
    if (this.voting) this.pool.votes.set(id, side);
    return { nick, side };
  }

  // The two named gifts always mean side 1 and side 2. Any other gift goes to the side its
  // sender wrote in chat; without one it lights the house instead of choosing.
  gift(id, name, giftName, coins, count = 1) {
    id = String(id);
    const nick = this.join(id, name);
    const total = Math.max(0, Math.round((Number(coins) || 0) * (Number(count) || 0)));
    if (!total) return { nick, side: null, total: 0 };
    this.donors.set(id, { name: nick, coins: (this.donors.get(id)?.coins ?? 0) + total });
    const g = norm(giftName);
    let side = this.gifts.findIndex((list) => list.includes(g));
    if (side < 0) side = this.pool.sides.get(id) ?? -1;
    if (side < 0) {
      this.spark += total;
      let lit = 0;
      while (this.spark >= this.coinsPerLamp && this.lamps < LAMPS) { this.spark -= this.coinsPerLamp; this.lamps++; lit++; }
      if (this.lamps === LAMPS) this.spark = Math.min(this.spark, this.coinsPerLamp);
      return { nick, side: null, total, lit };
    }
    const p = this.pool;
    p.coins[side] += total;
    p.firstAt[side] = ++p.tick;
    const fan = p.fans[side].get(id) ?? { id, name: nick, coins: 0 };
    fan.coins += total;
    p.fans[side].set(id, fan);
    return { nick, side, total, lit: 0 };
  }

  like(count) { this.likes += Math.max(0, Number(count) || 0); }
  takeLikes() { const n = this.likes; this.likes = 0; return n; }

  // --- voting ---
  openVote() { this.voting = true; }
  tally() {
    const v = [0, 0];
    for (const s of this.pool.votes.values()) v[s]++;
    return { coins: [...this.pool.coins], votes: v, fans: this.pool.fans.map((m) => [...m.values()].sort((a, b) => b.coins - a.coins)) };
  }
  // Coins decide. If they are level, comments decide. If those are level too, the side that
  // reached the score first wins; with nothing at all, the first choice.
  closeVote() {
    const { coins, votes } = this.tally();
    let side = 0;
    let by = 'nobody';
    if (coins[0] !== coins[1]) { side = coins[0] > coins[1] ? 0 : 1; by = 'gifts'; }
    else if (votes[0] !== votes[1]) { side = votes[0] > votes[1] ? 0 : 1; by = 'chat'; }
    else if (coins[0] > 0) { side = this.pool.firstAt[0] <= this.pool.firstAt[1] ? 0 : 1; by = 'first'; }
    this.voting = false;
    this.pool = this.emptyPool();
    return { side, by, coins, votes };
  }

  choose(side) {
    const o = this.current.options[side];
    if (o.kind === 'help') this.help.push(o.who);
    if (o.kind === 'clue') this.clues++;
    if (o.battery) this.battery = true;
    if (o.nameless) this.nameless = true;
    if (o.kind === 'higher') return 'asleep';
    if (o.kind === 'hang') return this.help.length >= HELP_FOR_SECRET ? 'home' : 'saved';
    return null;
  }

  // One ride up. The dark takes the lowest lit row, unless the lift runs on the battery.
  ride() {
    const dark = !this.battery;
    this.battery = false;
    if (dark) {
      this.lamps = Math.max(1, this.lamps - 1);
      this.asleep = [...this.awake, ...this.asleep].slice(0, 60);
      this.awake = [];
      this.fillRow();
    }
    this.floor = Math.min(this.floor + 1, this.floors.length - 1);
    return { dark };
  }

  residents() { return [...this.awake, ...this.asleep, ...this.waiting].map((r) => r.name); }
  topDonors(n = 3) { return [...this.donors.values()].sort((a, b) => b.coins - a.coins).slice(0, n); }
}
