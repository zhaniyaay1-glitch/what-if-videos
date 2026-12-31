// Every picture in the game, drawn as SVG text. The stage is 1080 x 1920.
export const SKIN = ['#F3C9A1', '#E3AC80', '#C98A5B', '#8A5836', '#5F3A23'];
const TOPS = ['#C9413B', '#3E78B2', '#2F8A5B', '#E3A72F', '#8D5AA5', '#F2EDE2', '#E07A4B'];
const HAIRS = ['#2B1A14', '#5A3825', '#C99A4E', '#D9D6CF', '#7A3420'];
export const esc = (s) => String(s).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const many = (n, f) => Array.from({ length: n }, (_, i) => f(i)).join('');
const hash = (s) => { let h = 7; for (const c of String(s)) h = Math.imul(h ^ c.codePointAt(0), 2654435761) >>> 0; h ^= h >>> 15; h = Math.imul(h, 2246822519) >>> 0; return (h ^ (h >>> 13)) >>> 0; };

// One person. x is the middle, y the feet, s the size (1 is about 360 px tall).
export function person(o) {
  const { x = 0, y = 0, s = 1, skin = SKIN[0], hair = '#3A241B', top = '#3E78B2', legs = '#33415C', arm = 'down', armL = 'down', cap, beard, bun, long, shut, who = '', behind = '', chest = '', front = '', cls = '' } = o;
  const limb = (d, p) => {
    const at = { down: [`Q${d * 74} -150 ${d * 66} -104`, 66, -96], up: [`Q${d * 92} -210 ${d * 96} -272`, 97, -286], hold: [`Q${d * 78} -150 ${d * 34} -138`, 30, -138], open: [`Q${d * 84} -176 ${d * 112} -196`, 124, -200] }[p];
    return `<g class="arm ${p}"><path d="M${d * 50} -195 ${at[0]}" stroke="${top}" stroke-width="30" fill="none" stroke-linecap="round"/><circle cx="${d * at[1]}" cy="${at[2]}" r="15" fill="${skin}"/></g>`;
  };
  return `<g transform="translate(${x} ${y}) scale(${s})"><ellipse rx="72" ry="11" opacity=".16"/><g class="p ${cls}" data-who="${who}">${behind}
<path d="M-34 -110V-14M34 -110V-14" stroke="${legs}" stroke-width="40"/><path d="M-60 -2Q-58 -24 -32 -24H-14V-2ZM60 -2Q58 -24 32 -24H14V-2Z" fill="#2B2320"/>
<g class="torso">${long ? `<path d="M-56 -290Q-66 -200 -46 -176H46Q66 -200 56 -290Z" fill="${hair}"/>` : ''}<path d="M-56 -100L-58 -176Q-58 -222 -18 -224H18Q58 -222 58 -176L56 -100Z" fill="${top}"/><path d="M20 -224Q58 -222 58 -176L56 -100H26Z" opacity=".08"/>
<rect x="-14" y="-240" width="28" height="26" rx="10" fill="${skin}"/>${chest}
<circle cx="-53" cy="-282" r="10" fill="${skin}"/><circle cx="53" cy="-282" r="10" fill="${skin}"/><rect x="-52" y="-338" width="104" height="110" rx="50" fill="${skin}"/>
<g fill="#E8735A" opacity=".28"><circle cx="-30" cy="-266" r="11"/><circle cx="30" cy="-266" r="11"/></g>
${shut ? '<path d="M-28 -284q8 7 16 0M12 -284q8 7 16 0" stroke="#2B1B15" stroke-width="4.5" fill="none" stroke-linecap="round"/>' : '<g class="eyes" fill="#2B1B15"><circle cx="-20" cy="-285" r="6.5"/><circle cx="20" cy="-285" r="6.5"/></g>'}
${cap ? '' : `<path d="M-31 -304Q-21 -311 -11 -305M31 -304Q21 -311 11 -305" stroke="${hair}" stroke-width="5" fill="none" stroke-linecap="round"/>`}
<path d="M-54 -292Q-60 -348 0 -350Q60 -348 54 -292Q44 -322 10 -322Q-34 -322 -54 -292Z" fill="${hair}"/>${bun ? `<circle cy="-358" r="20" fill="${hair}"/>` : ''}
${beard ? `<path d="M-46 -270Q-40 -${beard.long ? 180 : 214} 0 -${beard.long ? 170 : 212}Q40 -${beard.long ? 180 : 214} 46 -270Q24 -246 14 -266Q0 -274 -14 -266Q-24 -246 -46 -270Z" fill="${beard.c}"/>` : ''}
<path class="m0" d="M-14 -260Q0 -246 14 -260" stroke="#7A2E22" stroke-width="4.5" fill="none" stroke-linecap="round"/><path class="m1" d="M-13 -262Q0 -258 13 -262Q11 -240 0 -240Q-11 -240 -13 -262Z" fill="#7A2E22"/>
${cap ? `<path d="M-58 -304Q-56 -362 0 -362Q56 -362 58 -304Z" fill="${cap}"/><path d="M10 -312L82 -306Q88 -296 76 -294L10 -300Z" fill="${cap}"/><path d="M10 -306L80 -300 76 -294 10 -300Z" opacity=".2"/>` : ''}
${limb(-1, armL)}${limb(1, arm)}${front}</g></g></g>`;
}
const randomLook = (seed) => { const h = hash(seed); return { skin: SKIN[h % 5], hair: HAIRS[(h >> 3) % 5], top: TOPS[(h >> 6) % 7], bun: (h >> 9) % 3 === 0, long: (h >> 11) % 3 === 0, arm: (h >> 13) % 2 ? 'up' : 'down' }; };

const parcel = '<g transform="translate(0 -128)"><rect x="-54" y="-44" width="108" height="78" rx="5" fill="#C89358"/><rect x="-54" y="-44" width="108" height="18" fill="#DBAA70"/><rect x="-10" y="-44" width="20" height="78" fill="#EBD3A6"/><rect x="16" y="-14" width="30" height="20" fill="#FFF7E6"/></g>';
const plate = '<g transform="translate(0 -128)"><rect x="-76" y="-34" width="152" height="60" rx="7" fill="#E0B24A"/><rect x="-68" y="-26" width="136" height="44" rx="4" fill="none" stroke="#8A6420" stroke-width="3"/><text y="4" text-anchor="middle" font-family="Inter" font-weight="800" font-size="20" fill="#4A3410">Последний</text></g>';
const straps = '<path d="M-40 -222L-34 -104M40 -222L34 -104" stroke="#F2B544" stroke-width="13"/>';
const vest = (c) => `<path d="M-24 -224L0 -190 24 -224" fill="#FFF6E0"/><path d="M0 -190V-104" stroke="${c}" stroke-width="5"/>`;
const candle = '<g transform="translate(30 -150)"><rect x="-6" y="-26" width="12" height="34" fill="#FFF6E0"/><path class="flame" d="M0 -58Q12 -38 0 -28Q-12 -38 0 -58Z" fill="#FFB648"/><circle class="flame" cy="-40" r="34" fill="#FFD25E" opacity=".25"/></g>';
export const PEOPLE = {
  T: { top: '#E07A4B', cap: '#C9413B', arm: 'hold', armL: 'hold', chest: straps, front: parcel },
  K: { skin: SKIN[1], hair: '#6B4428', top: '#2F8A5B', legs: '#5B4636', arm: 'open', chest: vest('#1F6844') },
  A: { hair: '#C99A4E', top: '#E3A72F', legs: '#C9413B', bun: true, long: true },
  S: { skin: SKIN[1], hair: '#4A2E1E', top: '#8D5AA5', beard: { c: '#4A2E1E' } },
  O: { hair: '#D9D6CF', top: '#C9413B', legs: '#5B4636', bun: true, chest: '<g fill="#F2C063"><circle cx="-26" cy="-190" r="6"/><circle cx="24" cy="-160" r="6"/><circle cx="-10" cy="-140" r="6"/><circle cx="34" cy="-196" r="6"/></g>' },
  L: { skin: SKIN[2], hair: '#D9D6CF', top: '#33415C', legs: '#242F45', cap: '#3E4F70', beard: { c: '#E9E5DC', long: 1 }, chest: '<path d="M0 -222V-104" stroke="#F2C063" stroke-width="5" stroke-dasharray="6 18"/>' },
  V: { skin: SKIN[3], hair: '#2B1A14', top: '#3E78B2', arm: 'hold', front: candle },
};
export const actor = (who, o = {}) => person({ ...PEOPLE[who], who, ...o });
const thing = (x, y, inner, cls = '') => `<g transform="translate(${x} ${y})"><g class="${cls}">${inner}</g></g>`;

const room = (wall, stripe, floor, line, inner) => `<rect x="44" y="428" width="992" height="540" fill="${wall}"/><g fill="${stripe}" opacity=".5">${many(16, (i) => `<rect x="${66 + i * 62}" y="428" width="14" height="430"/>`)}</g><rect x="44" y="872" width="992" height="96" fill="${floor}"/><path d="M44 872H1036" stroke="${line}" stroke-width="10"/>${inner}`;
const stars = (n, seed) => many(n, (i) => `<circle cx="${44 + (hash(seed + i * 7) % 992)}" cy="${428 + (hash(seed + 'y' + i * 13) % 440)}" r="${1.5 + (i % 3)}" fill="#fff" opacity="${0.4 + (i % 4) * 0.15}"/>`);

// What is behind the lift doors on each floor. st: { age, names, taken }
export const ROOMS = {
  lobby: () => room('#BFD3C6', '#AFC6B8', '#8D8478', '#6E665B', `<rect x="44" y="700" width="992" height="172" fill="#3F7D6A"/><path d="M44 700H1036" stroke="#F2EDE2" stroke-width="8"/>
<rect x="92" y="486" width="220" height="176" rx="6" fill="#33415C"/>${many(12, (i) => `<g transform="translate(${104 + (i % 4) * 51} ${498 + Math.floor(i / 4) * 52})"><rect width="44" height="44" rx="3" fill="${i === 6 ? '#E0B24A' : '#5C7FA8'}"/><path d="M10 14H34" stroke="#1D2740" stroke-width="4"/></g>`)}
<g transform="translate(372 480)"><rect width="196" height="392" fill="#5B3A28"/><rect x="16" y="20" width="76" height="190" fill="#16233C"/><rect x="104" y="20" width="76" height="190" fill="#16233C"/><circle cx="60" cy="70" r="14" fill="#F2EDE2"/><path d="M98 0V392" stroke="#3E2517" stroke-width="6"/><circle cx="84" cy="240" r="7" fill="#E0B24A"/><circle cx="112" cy="240" r="7" fill="#E0B24A"/></g>
${thing(210, 872, '<path d="M-64 0Q-70 -44 -20 -46Q44 -50 56 -14Q60 0 50 0Z" fill="#D98A45"/><circle cx="-46" cy="-34" r="26" fill="#D98A45"/><path d="M-66 -50L-62 -74 -48 -58ZM-42 -58L-30 -74 -26 -50Z" fill="#D98A45"/><path d="M-60 -34q6 5 12 0M-42 -34q6 5 12 0" stroke="#5B3216" stroke-width="3" fill="none"/><path d="M-6 -46V-20M14 -47V-20M34 -40V-18" stroke="#B56A2C" stroke-width="7"/><path d="M50 -4Q90 -6 84 -34" stroke="#D98A45" stroke-width="14" fill="none" stroke-linecap="round"/>', 'breathe')}
<text x="286" y="800" font-family="Inter" font-weight="700" font-size="40" fill="#FFF9EC" opacity=".8" class="zz">z z</text>`),

  truth: () => room('#F9D7A2', '#EDB978', '#B5713F', '#8E5530', `<path d="M80 968Q300 890 560 968Z" fill="#C9413B"/><path d="M120 968Q300 908 516 968Z" fill="#E3A72F"/>
<rect x="92" y="486" width="170" height="122" fill="#7A4A2B"/><rect x="104" y="498" width="146" height="98" fill="#8CC4DA"/><path d="M104 596L150 540 186 576 212 548 250 596Z" fill="#4E8F63"/>
<path d="M470 428V474" stroke="#33415C" stroke-width="6"/><path d="M424 520Q470 440 516 520Z" fill="#2F8A5B"/><circle cx="470" cy="524" r="15" fill="#FFF3C4"/><path d="M424 522L336 872H604L516 522Z" fill="#FFF3C4" opacity=".26"/>
<g transform="translate(108 872)"><path d="M-30 0L-22 -64H22L30 0Z" fill="#C9413B"/><path d="M0 -64Q-54 -120 -40 -176Q-6 -140 0 -64Q0 -160 34 -200Q50 -130 0 -64" fill="#2F8A5B"/></g>${actor('K', { x: 330, y: 930, s: 1.05 })}`),

  silence: (st) => room('#C9CED8', '#BCC3D0', '#7C879C', '#5B6478', `<g transform="translate(110 470)"><rect width="170" height="210" rx="8" fill="#33415C"/><circle cx="85" cy="130" r="56" fill="#1D2740"/><circle cx="85" cy="130" r="20" fill="#5B6478"/><circle cx="85" cy="40" r="22" fill="#1D2740"/><path d="M14 14L156 196M156 14L14 196" stroke="#C9413B" stroke-width="12" stroke-linecap="round"/></g>
<g fill="none" stroke="#E9EDF4" stroke-width="10" stroke-linecap="round" class="hush"><path d="M330 540q30 34 0 68M362 520q50 54 0 108M394 500q70 74 0 148"/></g>
<g transform="translate(520 830)"><rect x="-54" y="0" width="108" height="10" fill="#8A5836"/><path d="M-44 10V44M44 10V44" stroke="#8A5836" stroke-width="9"/></g>${st.taken ? '' : actor('A', { x: 340, y: 920, s: 0.78, arm: 'up' })}`),

  day: (st) => {
    const age = st.age ?? 0;
    const look = [{ s: 0.5, beard: null, cls: 'grow' }, { s: 0.92 }, { s: 1, beard: { c: '#8C8078', long: 1 }, hair: '#8C8078' }][age];
    return room('#CFE3EE', '#BAD6E6', '#C49A62', '#94703F', `<circle cx="180" cy="560" r="78" fill="#FFF9EC" stroke="#33415C" stroke-width="14"/><g transform="translate(180 560)" stroke="#33415C" stroke-linecap="round"><path class="spin" d="M0 0V-52" stroke-width="8"/><path class="spin slow" d="M0 0V-34" stroke-width="11"/></g>
<g transform="translate(274 470)"><rect width="196" height="180" fill="#FFFDF6"/><rect class="daynight" x="12" y="12" width="172" height="156" fill="#7FC0E8"/><g class="sun"><circle cx="98" cy="70" r="26" fill="#FFD25E"/></g></g>
<g transform="translate(140 872)"><rect x="-56" y="-66" width="112" height="66" rx="8" fill="#2F8A5B"/><rect x="-40" y="-80" width="24" height="16" fill="#5B6478"/><rect x="16" y="-80" width="24" height="16" fill="#C9413B"/><path d="M6 -56L-14 -30H2L-6 -10 16 -38H0Z" fill="#FFD25E"/></g>${st.taken === 'S' ? '' : actor('S', { x: 548, y: 926, ...look })}`);
  },

  space: (st) => `<rect x="44" y="428" width="992" height="540" fill="#EADBC0"/><rect x="44" y="872" width="992" height="96" fill="#8A6A4B"/><path d="M44 872H1036" stroke="#6A4E35" stroke-width="10"/>
<rect x="84" y="462" width="400" height="330" fill="#FFFDF6"/><svg x="98" y="476" width="372" height="302" viewBox="98 476 372 302"><rect x="98" y="476" width="372" height="302" fill="#0B1530"/>${stars(60, 'sp')}<circle cx="300" cy="1050" r="380" fill="#3E86C2"/><path d="M160 716Q230 690 270 712T380 700" stroke="#EAF4FA" stroke-width="14" fill="none" stroke-linecap="round" opacity=".8"/><circle cx="410" cy="530" r="24" fill="#E9E5DC"/></svg><path d="M284 462V792" stroke="#FFFDF6" stroke-width="12"/>
${thing(560, 560, '<rect x="-40" y="-40" width="80" height="12" rx="5" fill="#A8683B"/><path d="M-32 -28V30M32 -28V30M-32 -40V-96H32V-40" stroke="#A8683B" stroke-width="10" fill="none"/>', 'float b')}${thing(150, 840, '<path d="M-44 -26H44Q40 24 0 24T-44 -26Z" fill="#C9413B"/><ellipse cy="-26" rx="44" ry="11" fill="#E9A23B"/>', 'float c')}${thing(200, 660, '<circle r="15" fill="#E9A23B"/><circle cx="34" cy="-22" r="9" fill="#E9A23B"/><circle cx="-28" cy="-30" r="7" fill="#D8344A"/>', 'float b')}
${st.taken ? '' : thing(370, 860, actor('O', { s: 0.95, arm: 'up', armL: 'up' }), 'float')}`,

  forgotten: (st) => room('#D5D8DD', '#C9CDD4', '#A3A8B2', '#8A909C', `${[[96, 480, 130, 160], [256, 510, 110, 110], [396, 474, 140, 130]].map(([x, y, w, h]) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="#F4F3EF" stroke="#8A909C" stroke-width="12"/><text x="${x + w / 2}" y="${y + h / 2 + 20}" text-anchor="middle" font-family="Cor" font-weight="700" font-size="62" fill="#B4B9C3">?</text>`).join('')}
<rect x="44" y="700" width="992" height="172" fill="#fff" opacity=".35"/>${st.taken ? '' : actor('L', { x: 340, y: 930, cls: 'fade' })}<g class="fog" fill="#fff" opacity=".5"><ellipse cx="200" cy="900" rx="220" ry="34"/><ellipse cx="520" cy="930" rx="240" ry="30"/></g>`),

  yours: (st) => {
    const names = [...(st.names ?? []), 'Вы', 'Вы', 'Вы'].slice(0, 3);
    return room('#8FA9BF', '#829DB5', '#6B5444', '#4C3A2E', `${names.map((n, i) => { const x = 74 + i * 146; return `<rect x="${x}" y="520" width="128" height="352" fill="${['#7A3E2C', '#2F5E7A', '#5A4A7A'][i]}"/><rect x="${x + 14}" y="534" width="100" height="120" fill="none" stroke="#000" stroke-opacity=".2" stroke-width="5"/><rect x="${x + 14}" y="720" width="100" height="136" fill="none" stroke="#000" stroke-opacity=".2" stroke-width="5"/><circle cx="${x + 108}" cy="700" r="8" fill="#E0B24A"/><rect x="${x - 6}" y="664" width="140" height="36" rx="4" fill="#E0B24A"/><text x="${x + 64}" y="690" text-anchor="middle" font-family="Inter" font-weight="700" font-size="21" fill="#3A2A10">${esc(n)}</text>`; }).join('')}
<rect x="512" y="520" width="112" height="352" fill="#FFE08A"/><path d="M512 520L560 540V890L512 872Z" fill="#5B3A28"/><path d="M560 872H640L720 968H470Z" fill="#FFE08A" opacity=".4"/>${st.taken ? many(3, (i) => person({ ...randomLook(names[i]), x: 138 + i * 146, y: 930, s: 0.82, arm: 'hold', front: candle })) : ''}`);
  },

  unbuilt: () => `<rect x="44" y="428" width="992" height="540" fill="#0B1F3C"/>${stars(70, 'un')}<g stroke="#5C8FC4" stroke-width="2" opacity=".45">${many(16, (i) => `<path d="M${44 + i * 62} 428V968"/>`)}${many(9, (i) => `<path d="M44 ${428 + i * 62}H1036"/>`)}</g>
<g transform="translate(120 428)" stroke="#F2B544" stroke-width="12" fill="none"><path d="M0 540V90M50 540V90M0 90H400M0 540L50 480 0 420 50 360 0 300 50 240 0 180 50 120"/><path class="hook" d="M330 90V210" stroke="#E9E5DC" stroke-width="5"/></g>${thing(450, 660, '<rect x="-70" y="-22" width="140" height="44" fill="#C9683F"/><path d="M-70 0H70M-24 -22V0M24 0V22" stroke="#EAD9C2" stroke-width="5"/>', 'hook')}
${many(22, (i) => { const r = Math.floor(i / 8); return `<rect class="brick" style="animation-delay:${(i * 0.22).toFixed(2)}s" x="${48 + (i % 8) * 74 + (r % 2) * 30}" y="${922 - r * 48}" width="70" height="44" fill="${i % 3 ? '#C9683F' : '#B4562F'}"/>`; })}`,
};

export const TAPE = '<g class="tape"><path d="M690 560h70v150q-35 24 -70 0Z" fill="#FFFDF6"/><path d="M702 590h46M702 612h46M702 634h30M702 656h46M702 678h36" stroke="#5B6478" stroke-width="5"/></g>';

// The lift: cabin, passengers, Tim, then the doors, which close in front of them.
export function lift({ floor, lamps, help = [], held = 'parcel', battery, nameless }) {
  const spots = [[704, 870, 0.7], [912, 870, 0.7], [742, 862, 0.62], [884, 862, 0.62], [808, 856, 0.6]];
  const riders = help.map((w, i) => { const [x, y, s] = spots[i]; return actor(w, { x, y, s: w === 'A' ? s * 0.78 : s }); });
  return `<rect x="640" y="440" width="384" height="452" fill="#7C879C"/><rect x="674" y="500" width="316" height="392" fill="#ECE6D0"/><path d="M776 500V892M888 500V892" stroke="#D0D3CF" stroke-width="5"/><path d="M674 760H990" stroke="#9AA6B8" stroke-width="12"/><rect x="674" y="880" width="316" height="14" fill="#5B6478"/>
${battery ? '<g transform="translate(730 884)"><rect x="-34" y="-44" width="68" height="44" rx="6" fill="#2F8A5B"/><path d="M4 -38L-8 -20H2L-4 -6 10 -24H0Z" fill="#FFD25E"/></g>' : ''}${riders.reverse().join('')}<g id="tim">${actor('T', { x: 822, y: 886, front: held === 'plate' ? plate : held === 'none' ? '' : parcel, ...(held === 'none' ? { arm: 'up', armL: 'down' } : {}) })}</g><g id="tape"></g>
<svg x="674" y="500" width="316" height="380" viewBox="674 500 316 380"><g class="door l"><rect x="674" y="500" width="158" height="380" fill="#A9B3C4"/><rect x="694" y="520" width="118" height="340" fill="#B9C3D2"/><path d="M830 500V880" stroke="#7C879C" stroke-width="4"/></g><g class="door r"><rect x="832" y="500" width="158" height="380" fill="#A9B3C4"/><rect x="852" y="520" width="118" height="340" fill="#B9C3D2"/></g></svg>
<rect x="640" y="500" width="34" height="392" fill="#A9B3C4"/><rect x="990" y="500" width="34" height="392" fill="#A9B3C4"/><rect x="664" y="448" width="250" height="44" rx="6" fill="#1D2740"/><text id="count" x="789" y="481" text-anchor="middle" font-family="Inter" font-weight="800" font-size="30" fill="#FFB648">${floor}</text>
<g data-who="D" class="speaker" transform="translate(966 470)"><circle r="21" fill="#1D2740"/><circle class="ear" r="13" fill="none" stroke="#5B6478" stroke-width="5"/><circle r="5" fill="#5B6478"/></g>
<rect x="1000" y="516" width="48" height="276" rx="10" fill="#1D2740"/><g id="lamps">${lampRow(lamps)}</g>${nameless ? '<g transform="translate(822 760)"><rect x="-46" y="-120" width="0" height="0"/></g>' : ''}`;
}
export const lampRow = (n) => many(8, (i) => `<circle cx="1024" cy="${770 - i * 33}" r="11" fill="${i < 8 - n ? '#3A4359' : '#FFD25E'}"/>`);

// --- the front of the house ---
function windowBox(cx, y, name, lit, seed) {
  const w = 140; const h = 130; const id = `w${cx}_${Math.round(y)}`; const look = randomLook(name || seed);
  const empty = !name && hash(seed) % 4 === 0;
  return `<rect x="${cx - 78}" y="${y - 8}" width="156" height="146" fill="${lit ? '#FFFDF6' : '#5B6478'}"/><rect x="${cx - 70}" y="${y}" width="${w}" height="${h}" fill="${lit ? '#FBD784' : '#1D2740'}"/><clipPath id="${id}"><rect x="${cx - 70}" y="${y}" width="${w}" height="${h}"/></clipPath><g clip-path="url(#${id})">${lit ? `<rect x="${cx + 36}" y="${y}" width="34" height="${h}" fill="#D99A63" opacity=".55"/>` : ''}<g opacity="${lit ? 1 : 0.34}">${empty ? '' : person({ ...look, x: cx - 6, y: y + h + 58, s: 0.52, shut: !lit, arm: lit ? look.arm : 'down' })}</g></g>${name ? `<rect x="${cx - 78}" y="${y + h + 14}" width="156" height="38" fill="${lit ? '#33415C' : '#2A3247'}"/><text x="${cx}" y="${y + h + 41}" text-anchor="middle" font-family="Inter" font-weight="600" font-size="23" fill="${lit ? '#FFF6E0' : '#8C96AE'}">${esc(name)}</text>` : ''}`;
}
export function facadeRow(y, names, lit, seed = y) {
  return `<rect x="60" y="${y - 34}" width="960" height="237" fill="${lit ? '#E9DFCB' : '#3A4359'}"/><rect x="446" y="${y - 34}" width="188" height="237" fill="${lit ? '#E07A4B' : '#55434F'}"/><path d="M60 ${y - 34}H1020" stroke="${lit ? '#C9BDA5' : '#2A3247'}" stroke-width="5"/>${[164, 352, 540, 728, 916].map((x, i) => windowBox(x, y, names[i], lit, `${seed}-${i}`)).join('')}`;
}

// --- the two balconies: this is where gifts decide ---
export const GIFTS = {
  Rose: { ask: 'Подарите розу', icon: '<path d="M0 6Q4 34 0 58" stroke="#2F7D4F" stroke-width="7" fill="none"/><path d="M2 36Q22 22 28 34Q18 46 2 40Z" fill="#3E9A62"/><circle cy="-8" r="26" fill="#D8344A"/><path d="M-26 -10Q-10 14 0 4Q12 14 26 -10Q22 20 0 20Q-22 20 -26 -10Z" fill="#B3213A"/><path d="M-10 -12Q0 -26 11 -12Q2 0 -10 -12Z" fill="#F0697A"/>' },
  'Ice Cream Cone': { ask: 'Подарите мороженое', icon: '<path d="M-22 6L0 60 22 6Z" fill="#D9954A"/><path d="M-14 14L8 40M14 14L-8 40" stroke="#B87530" stroke-width="4"/><circle cy="-10" r="26" fill="#FFF1DC"/><path d="M-26 -8Q-20 14 -10 4Q0 16 10 4Q20 14 26 -8Z" fill="#F7B9C4"/><circle cx="6" cy="-34" r="8" fill="#D8344A"/>' },
  GG: { ask: 'Подарите GG', icon: '<rect x="-34" y="-28" width="68" height="60" rx="14" fill="#FFD25E"/><text y="16" text-anchor="middle" font-family="Inter" font-weight="800" font-size="36" fill="#33415C">GG</text>' },
  'Finger Heart': { ask: 'Подарите сердечко', icon: '<path d="M0 44Q-44 14 -34 -14Q-22 -36 0 -12Q22 -36 34 -14Q44 14 0 44Z" fill="#F0697A"/><path d="M-20 -8Q-16 -18 -8 -14" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round"/>' },
  Doughnut: { ask: 'Подарите пончик', icon: '<circle r="36" fill="#D9954A"/><path d="M-32 0A32 32 0 1 1 32 0Q24 14 14 6T-8 10T-32 0Z" fill="#F7B9C4"/><circle r="12" fill="#A9653B"/>' },
};
const plural = (n) => { const a = n % 10; const b = n % 100; return a === 1 && b !== 11 ? 'монета' : a > 1 && a < 5 && (b < 12 || b > 14) ? 'монеты' : 'монет'; };
export function balcony(side, { open, label, gift, coins, votes, fans, won, lost }) {
  const x = side ? 556 : 62; const w = 462; const [col, dark] = side ? ['#C95F32', '#9C4722'] : ['#2F6FA8', '#1F5486'];
  const g = GIFTS[gift] ?? { ask: `Подарок ${gift}`, icon: GIFTS.GG.icon }; const size = Math.min(47, Math.floor(700 / Math.max(1, label.length)));
  return `<g class="balcony ${won ? 'won' : ''} ${lost ? 'lost' : ''}"><rect x="${x}" y="1096" width="${w}" height="130" fill="${open || won ? '#FBD784' : '#D9B877'}" stroke="#FFFDF6" stroke-width="10"/><path d="M${x + w / 2} 1096V1226" stroke="#FFFDF6" stroke-width="8"/>
<clipPath id="b${side}"><rect x="${x - 10}" y="1050" width="${w + 20}" height="160"/></clipPath><g clip-path="url(#b${side})">${fans.slice(0, 4).map((f, i) => person({ ...randomLook(f.name), x: x + (side ? 94 : 48) + i * 92, y: 1306, s: 0.56 })).join('')}</g>
<rect x="${x - 8}" y="1204" width="${w + 16}" height="196" fill="${col}"/>${many(19, (i) => `<path d="M${x + 12 + i * 24.4} 1212V1400" stroke="${dark}" stroke-width="4" opacity=".4"/>`)}<rect x="${x - 14}" y="1196" width="${w + 28}" height="16" fill="#FFFDF6"/><rect x="${x - 14}" y="1396" width="${w + 28}" height="12" fill="${dark}"/><rect x="${x + 8}" y="1224" width="${w - 16}" height="162" fill="${col}"/>
<g transform="translate(${x + 54} 1292) scale(1.12)"><g class="${open ? 'wiggle' : ''}">${g.icon}</g></g><text x="${x + 106}" y="1262" font-family="Inter" font-weight="600" font-size="27" fill="#FFF6E0">${esc(g.ask)}</text><text x="${x + 104}" y="1314" font-family="Cor" font-weight="700" font-size="${size}" fill="#fff">${esc(label)}</text>
<text x="${x + 106}" y="1368" font-family="Inter" font-weight="800" font-size="38" fill="#FFE08A">${coins}<tspan dx="10" font-size="25" font-weight="500" fill="#FFF6E0">${plural(coins)}${votes ? ` и ${votes} в чате` : ''}</tspan></text><text x="${x + w - 18}" y="1262" text-anchor="end" font-family="Inter" font-weight="800" font-size="30" fill="#FFE08A">${side + 1}</text></g>`;
}

// --- the last picture ---
export function ending(kind, { names, help }) {
  const cols = [366, 453, 540, 627, 714]; let i = 0;
  const wins = many(11, (r) => cols.map((x) => { const y = 1190 - r * 88; const candleHere = kind === 'home' && r === 6 && x === 366; const d = (kind === 'asleep' ? r * 0.75 + (x % 5) * 0.1 : 0.8 + r * 0.55 + (x % 7) * 0.08).toFixed(2);
    return `<rect x="${x - 34}" y="${y}" width="68" height="58" fill="#5B6478"/><rect x="${x - 29}" y="${y + 5}" width="58" height="48" fill="#1D2740"/><g class="${kind === 'asleep' ? 'lightoff' : 'lighton'}" style="animation-delay:${d}s"><rect x="${x - 34}" y="${y}" width="68" height="58" fill="#FFFDF6"/><rect x="${x - 29}" y="${y + 5}" width="58" height="48" fill="#FBD784"/><svg x="${x - 29}" y="${y + 5}" width="58" height="48" viewBox="0 0 58 48">${candleHere ? actor('K', { x: 20, y: 74, s: 0.22, arm: 'down' }) + actor('D2', { x: 42, y: 74, s: 0.22 }) : (i++, person({ ...randomLook((names[i] ?? 'z') + i), x: 29, y: 74, s: 0.22 }))}</svg></g>`; }).join(''));
  const crowd = kind === 'home' ? `${actor('T', { x: 540, y: 1560, s: 0.9, front: '', arm: 'up', armL: 'down' })}${help.map((w, k) => actor(w, { x: [360, 720, 230, 850, 960][k], y: 1540 + (k % 2) * 24, s: w === 'A' ? 0.56 : 0.76, arm: 'up' })).join('')}` : '';
  return `<rect width="1080" height="1920" fill="url(#night)"/><g>${many(50, (k) => `<circle cx="${hash('q' + k) % 1080}" cy="${hash('r' + k * 3) % 1000}" r="${1.5 + (k % 3)}" fill="#fff" opacity=".6"/>`)}</g>${kind === 'asleep' ? '' : '<rect class="dawn" width="1080" height="1920" fill="url(#dawn)"/>'}<path d="M0 1200V1120H70V1080H150V1140H230V1100H300V1200ZM780 1200V1090H860V1130H930V1060H1010V1120H1080V1200Z" fill="#24395C"/><rect y="1190" width="1080" height="730" fill="#2F5B45"/>
<rect x="310" y="${kind === 'asleep' ? -40 : 270}" width="460" height="1080" fill="#E9DFCB"/><rect x="497" y="${kind === 'asleep' ? -40 : 270}" width="86" height="1080" fill="#E07A4B"/><rect x="744" y="${kind === 'asleep' ? -40 : 270}" width="26" height="1080" opacity=".12"/><rect x="310" y="1040" width="460" height="310" fill="#E9DFCB"/><rect x="497" y="1040" width="86" height="250" fill="#E07A4B"/>${kind === 'asleep' ? '<rect class="shade" x="310" y="-40" width="460" height="1390" fill="#0B1530"/>' : ''}${wins}${kind === 'asleep' ? '<g class="tinylift"><rect x="516" y="0" width="48" height="66" rx="4" fill="#FFD25E"/><rect x="516" y="0" width="48" height="66" rx="4" fill="none" stroke="#33415C" stroke-width="6"/><path d="M540 0V66" stroke="#33415C" stroke-width="4"/></g>' : ''}
<rect x="430" y="1290" width="220" height="160" fill="#7C879C"/><rect x="414" y="1276" width="252" height="22" fill="#33415C"/><rect x="462" y="1316" width="156" height="134" fill="${kind === 'home' ? '#FFE9B0' : '#3E2517'}"/>${kind === 'home' ? '' : '<rect x="474" y="1328" width="60" height="60" fill="#FFD25E" opacity=".5"/><rect x="546" y="1328" width="60" height="60" fill="#FFD25E" opacity=".5"/>'}<path d="M462 1450H618L760 1920H320Z" fill="#A79F92"/>${crowd}<rect width="1080" height="480" fill="url(#top)"/>`;
}
PEOPLE.D2 = { hair: '#D9D6CF', top: '#8D5AA5', bun: true };
export const DEFS = `<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#0B2340"/><stop offset=".5" stop-color="#3F7FB0"/><stop offset="1" stop-color="#1A2C4A"/></linearGradient><linearGradient id="night" x2="0" y2="1"><stop stop-color="#081A30"/><stop offset="1" stop-color="#22406B"/></linearGradient><linearGradient id="dawn" x2="0" y2="1"><stop offset=".1" stop-color="#2A6CA5"/><stop offset=".62" stop-color="#F6B98A"/></linearGradient><linearGradient id="top" x2="0" y2="1"><stop stop-color="#081A30" stop-opacity=".97"/><stop offset=".72" stop-color="#081A30" stop-opacity=".9"/><stop offset="1" stop-color="#081A30" stop-opacity="0"/></linearGradient><clipPath id="cut"><rect x="28" y="404" width="1024" height="564"/></clipPath><clipPath id="low"><rect y="1428" width="1080" height="492"/></clipPath></defs>`;
