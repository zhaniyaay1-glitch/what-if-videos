import test from 'node:test';
import assert from 'node:assert/strict';
import { EventEmitter, once } from 'node:events';
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
import { WebSocket } from 'ws';
import * as schema from 'tiktok-live-connector';
import { createServer } from '../server.js';
import { GiftCounter, readComment, readLike } from '../lib/tiktok.js';

// A real TikTok message: packed and unpacked with TikTok's own message format.
const blank = (type, d) => ({ ...schema[type].decode(new Uint8Array()), ...d });
const pack = (type, { user, gift: g, common, ...d }) => schema[type].decode(schema[type].encode(blank(type, {
  ...d, ...(user && { user: blank('User', user) }), ...(g && { gift: blank('Gift', g) }), ...(common && { common: blank('CommonMessageData', common) }) })).finish());
const gift = (n, end, extra = {}) => pack('WebcastGiftMessage', { giftId: '5655', groupId: '77', repeatCount: n, repeatEnd: end, user: { id: '9', nickname: 'Лера' }, gift: { id: '5655', name: 'Rose', diamondCount: 1, combo: true }, ...extra });

test('a held-down gift is counted once per piece', () => {
  const c = new GiftCounter(); const got = [gift(1, 0), gift(3, 0), gift(7, 0), gift(7, 1)].map((d) => c.read(d)?.count ?? 0);
  assert.deepEqual(got, [1, 2, 4, 0]);
  assert.equal(c.read(gift(2, 1)).count, 2);
});
test('a big single gift', () => {
  const e = new GiftCounter().read(gift(1, 0, { gift: { name: 'Lion', diamondCount: 29999, combo: false } }));
  assert.deepEqual([e.gift, e.coins, e.count, e.id, e.name], ['Lion', 29999, 1, '9', 'Лера']);
});
test('the same message twice is one gift', () => { const c = new GiftCounter(); const d = gift(1, 1, { common: { msgId: '5' } }); assert.ok(c.read(d)); assert.equal(c.read(d), null); });
test('comments and likes', () => {
  assert.deepEqual(readComment(pack('WebcastChatMessage', { content: '2', user: { id: '4', nickname: 'Дана' } })), { t: 'comment', id: '4', name: 'Дана', text: '2' });
  assert.deepEqual(readLike(pack('WebcastLikeMessage', { count: 15 })), { t: 'like', count: 15 });
});

async function up(t, opts) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'game-')); const s = createServer({ configFile: path.join(dir, 'c.json'), ...opts });
  s.server.listen(0, '127.0.0.1'); await once(s.server, 'listening'); t.after(() => { for (const c of s.wss.clients) c.terminate(); s.server.close(); }); return { ...s, dir, port: s.server.address().port };
}
test('gifts travel from the live to the game, and it reconnects by itself', async (t) => {
  const made = []; const s = await up(t, { retryMs: 20, makeConnection: (u) => { const c = new EventEmitter(); c.user = u; c.connect = async () => { if (made.length === 1) throw new Error('offline'); }; c.disconnect = async () => {}; made.push(c); return c; } });
  const ws = new WebSocket(`ws://127.0.0.1:${s.port}/live`); const got = []; ws.on('message', (m) => got.push(JSON.parse(m)));
  const until = async (f) => { for (let i = 0; i < 200; i++) { const r = got.find(f); if (r) return r; await new Promise((r) => setTimeout(r, 10)); } throw new Error('never came: ' + JSON.stringify(got)); };
  await once(ws, 'open'); ws.send(JSON.stringify({ t: 'start', user: 'https://www.tiktok.com/@my.name/live', gift1: 'Rose', gift2: 'Heart' }));
  await until((e) => e.state === 'waiting'); await until((e) => e.state === 'on');
  assert.equal(made[1].user, 'my.name'); made[1].emit('gift', gift(2, 1)); assert.equal((await until((e) => e.t === 'gift')).count, 2);
  made[1].emit('gift', null); made[1].emit('disconnected'); await new Promise((r) => setTimeout(r, 60)); assert.equal(made.length, 3);
  assert.equal(JSON.parse(fs.readFileSync(path.join(s.dir, 'c.json'))).gift2, 'Heart');
});
test('files outside the game folder and other sites are refused', async (t) => {
  const s = await up(t, { makeConnection: () => {} }); const u = `http://127.0.0.1:${s.port}`;
  assert.equal((await fetch(u + '/story.js')).status, 200); assert.notEqual((await fetch(u + '/..%2fserver.js')).status, 200); assert.equal((await fetch(u + '/%ff')).status, 400);
  const bad = new WebSocket(`ws://127.0.0.1:${s.port}/live`, { origin: 'http://evil.example' }); const [err] = await once(bad, 'error'); assert.match(err.message, /401/);
});
