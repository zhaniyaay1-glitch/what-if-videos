// Turns the raw TikTok LIVE messages into the few simple events the game needs.
const person = (u) => ({ id: String(u?.id ?? u?.userId ?? u?.displayId ?? u?.uniqueId ?? ''), name: u?.nickname || u?.displayId || u?.uniqueId || '' });

export class GiftCounter {
  constructor() { this.streaks = new Map(); this.seen = new Set(); }
  // While a viewer holds a gift down, TikTok resends the growing total. Only the new part counts.
  read(d) {
    const g = d.gift ?? d.giftDetails ?? d.extendedGiftInfo ?? {};
    const user = person(d.user);
    const msg = d.common?.msgId;
    if (msg && msg !== '0') {
      if (this.seen.has(msg)) return null;
      this.seen.add(msg);
      if (this.seen.size > 5000) this.seen.delete(this.seen.values().next().value);
    }
    const total = Math.max(1, Number(d.repeatCount) || 1);
    const combo = g.combo ?? (g.giftType === 1 || g.type === 1);
    let count = total;
    if (combo) {
      const key = `${user.id}:${d.giftId}:${d.groupId}`;
      count = Math.max(0, total - (this.streaks.get(key) ?? 0));
      if (Number(d.repeatEnd)) this.streaks.delete(key);
      else { this.streaks.set(key, Math.max(total, this.streaks.get(key) ?? 0)); if (this.streaks.size > 2000) this.streaks.delete(this.streaks.keys().next().value); }
    }
    if (!count) return null;
    const ext = d.extendedGiftInfo ?? {};
    return { t: 'gift', ...user, gift: g.name || g.giftName || ext.name || String(d.giftId), coins: Number(g.diamondCount ?? ext.diamond_count ?? 0), count };
  }
}

export const readComment = (d) => ({ t: 'comment', ...person(d.user), text: String(d.content ?? d.comment ?? '').slice(0, 200) });
export const readLike = (d) => ({ t: 'like', count: Number(d.count ?? d.likeCount ?? 1) || 1 });
export const readJoin = (d) => ({ t: 'join', ...person(d.user) });

// Keeps one live connected, and tries again by itself when it drops or has not started yet.
export class TikTokLink {
  constructor(send, makeConnection, { retryMs = 30000 } = {}) { Object.assign(this, { send, makeConnection, retryMs, run: 0, status: { t: 'status', state: 'off' } }); }
  say(state, note = '') { this.status = { t: 'status', state, note, user: this.user }; this.send(this.status); }
  async start(user) {
    await this.stop();
    this.user = String(user).trim().replace(/^.*@/, '').replace(/[/?].*$/, '');
    if (!/^[\w.]{2,30}$/.test(this.user)) return this.say('error', 'Проверьте ник TikTok');
    this.dial(++this.run);
  }
  async stop() { this.run++; clearTimeout(this.timer); const c = this.conn; this.conn = null; try { await c?.disconnect(); } catch { /* already closed */ } }
  async dial(run) {
    if (run !== this.run) return;
    const again = (state, note) => { if (run !== this.run) return; clearTimeout(this.timer); this.say(state, note); this.timer = setTimeout(() => this.dial(run), this.retryMs); };
    this.say('connecting');
    try {
      const c = await this.makeConnection(this.user);
      if (run !== this.run) return;
      this.conn = c;
      const gifts = new GiftCounter();
      const on = (name, read) => c.on(name, (d) => { if (run !== this.run) return; try { const e = read(d); if (e) this.send(e); } catch (err) { console.error('Bad event', name, err.message); } });
      on('gift', (d) => gifts.read(d)); on('chat', readComment); on('like', readLike); on('member', readJoin);
      c.on('error', (e) => console.error('TikTok:', e?.info ?? '', e?.exception?.message ?? e?.message ?? ''));
      c.on('disconnected', () => again('waiting', 'Связь пропала, подключаюсь снова'));
      c.on('streamEnd', () => again('waiting', 'Эфир закончился, жду новый'));
      await c.connect();
      if (run !== this.run) { try { await c.disconnect(); } catch { /* closed */ } return; }
      this.say('on');
    } catch (e) {
      console.error('TikTok:', e?.message ?? e);
      again('waiting', 'Эфир не найден. Начните эфир, игра подключится сама');
    }
  }
}
