import test from 'node:test';
import assert from 'node:assert/strict';
import { Engine, LAMPS } from '../public/engine.js';
import { cleanName } from '../public/names.js';
import { FLOORS, ENDINGS, allLines } from '../public/story.js';
const make = () => new Engine(FLOORS);

test('named gifts choose a side and coins decide', () => {
  const e = make(); e.openVote();
  e.gift('a', 'Ann', 'Rose', 1, 5); e.gift('b', 'Bob', 'ice cream cone', 1, 6);
  assert.deepEqual(e.tally().coins, [5, 6]);
  assert.deepEqual([e.closeVote().side, e.voting], [1, false]);
});
test('coins beat comments', () => {
  const e = make(); e.openVote();
  for (let i = 0; i < 50; i++) e.comment(i, 'u' + i, '2');
  e.gift('a', 'Ann', 'Rose', 1, 1);
  const r = e.closeVote(); assert.equal(r.side, 0); assert.equal(r.by, 'gifts');
});
test('without gifts the chat decides, one vote each, last word counts', () => {
  const e = make(); e.openVote();
  e.comment(1, 'a', '1'); e.comment(1, 'a', '1'); e.comment(2, 'b', '1'); e.comment(2, 'b', '2!'); e.comment(3, 'c', ' 2 ');
  e.comment(4, 'd', '12'); e.comment(5, 'e', 'привет 1');
  const r = e.closeVote(); assert.deepEqual(r.votes, [1, 2]); assert.equal(r.side, 1); assert.equal(r.by, 'chat');
});
test('a silent chat never stops the game', () => {
  const e = make(); e.openVote(); const r = e.closeVote(); assert.equal(r.side, 0); assert.equal(r.by, 'nobody');
});
test('equal coins and no comments: first to reach the score', () => {
  const e = make(); e.openVote(); e.gift('b', 'B', 'Ice Cream Cone', 1, 3); e.gift('a', 'A', 'Rose', 1, 3);
  assert.equal(e.closeVote().side, 1);
});
test('a gift sent between votes counts in the next one, only once', () => {
  const e = make(); e.gift('a', 'A', 'Ice Cream Cone', 1, 2); e.openVote(); assert.equal(e.closeVote().side, 1);
  e.openVote(); assert.deepEqual(e.tally().coins, [0, 0]);
});
test('unspent gifts survive a new story', () => { const e = make(); e.gift('a', 'A', 'Rose', 1, 2); e.reset(); assert.deepEqual(e.tally().coins, [2, 0]); });
test('any other gift follows the sender\'s comment, or lights the house', () => {
  const e = make(); e.ride(); e.ride(); assert.equal(e.lamps, LAMPS - 2);
  e.openVote(); e.comment('a', 'A', '2'); assert.equal(e.gift('a', 'A', 'Lion', 500).side, 1);
  const r = e.gift('b', 'B', 'Donut', 15); assert.equal(r.side, null); assert.equal(r.lit, 1); assert.equal(e.lamps, LAMPS - 1);
  assert.deepEqual(e.tally().coins, [0, 500]);
});
test('a ride darkens one row, the battery saves it once', () => {
  const e = make(); e.join(1, 'a'); e.ride(); assert.equal(e.asleep.length, 1);
  e.join(1, 'a'); assert.equal(e.asleep.length, 0); assert.equal(e.awake.length, 1);
  e.floor = 3; e.choose(0); assert.equal(e.ride().dark, false); assert.equal(e.lamps, 7); assert.equal(e.ride().dark, true);
});
const play = (sides) => { const e = make(); let end; sides.forEach((s, i) => { end = e.choose(s); if (i < sides.length - 1) e.ride(); }); return [end, e]; };
test('endings', () => {
  assert.equal(play([0, 0, 1, 0, 1, 0, 1, 1])[0], 'asleep');
  assert.equal(play([0, 0, 1, 0, 1, 0, 1, 0])[0], 'saved');
  const [end, e] = play([0, 0, 0, 1, 0, 1, 1, 0]); assert.equal(end, 'home'); assert.equal(e.help.length, 4); assert.equal(e.nameless, true);
  assert.equal(play([0, 0, 0, 1, 0, 1, 0, 1])[0], 'asleep');
});
test('every way through the story ends, and someone always turns the crank', () => {
  for (let m = 0; m < 256; m++) {
    const [end, e] = play([...Array(8)].map((_, i) => (m >> i) & 1));
    assert.ok(ENDINGS[end]);
    if (end === 'home') assert.ok(e.help.includes('L') || e.help.includes('O'));
    assert.ok(e.lamps >= 1);
  }
});
test('line ids are unique', () => { const ids = allLines().map((l) => l[0]); assert.equal(new Set(ids).size, ids.length); });
test('names are safe to show', () => {
  assert.equal(cleanName('Лера'), 'Лера'); assert.equal(cleanName('madi_07'), 'madi_07');
  for (const n of ['х у й', 'xуй', 'F.u.c.k', 'сyка', 'мой t.me/abc', 'звони 8 777 123 45 67', '<b></b>🔥', '', null, '​', 'site.com']) assert.match(cleanName(n, 5), /^Жилец \d{3}$|^b/, String(n));
  assert.ok(!/[<>&"]/.test(cleanName('<img src=x onerror=1>'))); assert.ok([...cleanName('а'.repeat(50))].length <= 11);
});
test('thousands of viewers do not grow memory without end', () => {
  const e = make(); for (let i = 0; i < 5000; i++) { e.join(i, 'user' + i); if (i % 50 === 0) e.ride(); }
  assert.ok(e.waiting.length <= 200 && e.asleep.length <= 60);
});
