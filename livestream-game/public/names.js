// Nicknames appear on the stream, and TikTok holds the streamer responsible for what is
// on screen, so anything doubtful is replaced with a neutral "Жилец 123".
const LOOKALIKE = { a: 'а', b: 'в', c: 'с', e: 'е', k: 'к', m: 'м', h: 'н', o: 'о', p: 'р', t: 'т', x: 'х', y: 'у', u: 'у', i: 'и', 0: 'о', 3: 'з', 4: 'ч', 6: 'б', '@': 'а', ё: 'е' };
const BAD_RU = ['хуй', 'хуе', 'хуя', 'хуи', 'пизд', 'ебат', 'ебан', 'ебал', 'ебло', 'уеб', 'заеб', 'бляд', 'блят', 'мудак', 'мудил', 'гандон', 'гондон', 'пидор', 'пидар', 'педик', 'шлюх', 'сука', 'суки', 'залуп', 'дроч', 'хохол', 'хохл', 'кацап', 'москал', 'чурк', 'хач', 'жид', 'ниггер', 'нигер', 'гитлер', 'фашист', 'нацист', 'котак', 'қотақ', 'амын', 'сигейн', 'шешен', 'порно', 'секс', 'казино'];
const BAD_EN = ['fuck', 'shit', 'cunt', 'bitch', 'nigg', 'fag', 'rape', 'whore', 'slut', 'dick', 'cock', 'pussy', 'porn', 'sex', 'hitler', 'nazi', 'heil', 'kotak', 'xuy', 'huy', 'pizd', 'blya', 'pidor', 'pidar', 'ebal', 'casino', '1488'];
const LINK = /https?:|www\.|t\.me|\.(com|ru|kz|net|org|io|me|xyz)\b|\+?\d[\d\s()-]{8,}/i;

export function residentNumber(id) {
  let h = 0;
  for (const c of String(id)) h = (h * 31 + c.codePointAt(0)) >>> 0;
  return (h % 900) + 100;
}

export function cleanName(raw, id = raw) {
  const fallback = `Жилец ${residentNumber(id ?? '')}`;
  let s = String(raw ?? '').normalize('NFKC').replace(/[^\p{L}\p{N} ._-]/gu, '').replace(/\s+/g, ' ').trim();
  if (!s || !/[\p{L}\p{N}]/u.test(s) || LINK.test(String(raw))) return fallback;
  const low = s.toLowerCase();
  const latin = low.replace(/[^a-z0-9]/g, '');
  const cyr = [...low].map((c) => LOOKALIKE[c] ?? c).join('').replace(/[^\p{L}]/gu, '');
  if (BAD_EN.some((w) => latin.includes(w)) || BAD_RU.some((w) => cyr.includes(w))) return fallback;
  const chars = [...s];
  return chars.length > 11 ? chars.slice(0, 10).join('').trimEnd() + '…' : s;
}
