// Who is visiting? Works out how everybody in the museum is related to the visitor, so "your great-grandmother" is true for whoever reads it.
// The museum's texts are written for one person (config.visitors.me). Everybody else gets their own words here. What a visitor types stays on their own device.
let P, N, C, W, ref; const store = typeof localStorage === 'undefined' ? null : localStorage;
export const HOW = [['child', 'the son or daughter of', 1], ['grand', 'a grandchild of', 2], ['great', 'a great-grandchild of', 3], ['great2', 'a great-great-grandchild of', 4], ['sib', 'a brother or sister of', 0], ['niece', 'a niece or nephew of', 0], ['wed', 'the husband or wife of', 0]];
export const who = { name: '', links: [], me: true, roots: [], full: true, asked: false };
const cap = s => s.replace(/^./, c => c.toUpperCase()), bin = n => n.toString(2), poss = s => /s$/.test(s) ? s + '’' : s + '’s';
const ord = n => n + (n % 100 > 10 && n % 100 < 14 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] || 'th'), times = r => r === 1 ? 'once' : r === 2 ? 'twice' : r + ' times';
export const refName = () => ref.name.split(' ')[0];
const sex = p => p === ref ? W?.sex : /^p\d/.test(p.id) || /^s\d/.test(p.id) ? (+p.id.slice(1) === 1 || +p.id.slice(1) % 2 === 0 ? 'm' : 'f') : /^(Sister|Aunt)/.test(p.kin0) ? 'f' : /^(Brother|Uncle)/.test(p.kin0) ? 'm' : '';
const cous = s => { const m = /^(Half )?(\d+)\w\w cousin(?:, (once|twice|(\d+) times) removed)?/.exec(s); return m && { half: !!m[1], c: +m[2], r: m[3] === 'once' ? 1 : m[3] === 'twice' ? 2 : +(m[4] || 0) }; };
// A person's place in the pedigree: the numbered ancestors they come from, and how many steps up each one is.
function roots(p) {
  const o = [{ t: p.id, n: 1, d: 0 }];
  if (/^p\d/.test(p.id)) for (const n of [p.n, ...(p.also || [])]) o.push({ t: 'p', n: +n, d: 0 }); else if (/^s\d/.test(p.id)) o.push({ t: 's', n: +p.id.slice(1), d: 0 });
  else if (p.fam?.father) o.push({ t: 'p', n: p.fam.father, d: 1 }, { t: 'p', n: p.fam.mother, d: 1 }); else if (p.root) { const k = cous(p.kin0); if (k && bin(p.root).length - 1 === k.c + 1 + k.r) o.push({ t: 'p', n: p.root, d: k.c + 1, half: k.half }); }
  return o;
}
const parents = p => roots(p).filter(r => r.t.length === 1).flatMap(r => r.d ? [{ ...r }] : [{ t: r.t, n: 2 * r.n, d: 1 }, { t: r.t, n: 2 * r.n + 1, d: 1 }]);
function common(A, B) {                                    // the nearest shared ancestor: steps up from each side
  let m = null; for (const a of A) for (const b of B) { if (a.t !== b.t) continue; const x = bin(a.n), y = bin(b.n); let u, v, s; if (y.startsWith(x)) { u = a.d + y.length - x.length; v = b.d; } else if (x.startsWith(y)) { u = a.d; v = b.d + x.length - y.length; } else continue;
    s = a.sd ?? (a.d === 1 ? a.n % 2 ? 'f' : 'm' : a.d === 0 && y.length > x.length ? y[x.length] === '0' ? 'm' : 'f' : ''); if (!m || u + v < m.u + m.v) m = { u, v, s, half: b.half }; } return m;
}
function word({ u, v, s, half }, x) {
  const g = (k, m, f, z) => { const w = x === 'm' ? m : x === 'f' ? f : z; return k === 0 ? w : k === 1 ? 'great-' + w : ord(k) + ' great-' + w; }, side = s && u > 1 ? `, ${s === 'm' ? 'father' : 'mother'}'s side` : '';
  if (!u && !v) return ''; if (!v) return (u === 1 ? g(0, 'father', 'mother', 'parent') : g(u - 2, 'grandfather', 'grandmother', 'grandparent')) + side; if (!u) return v === 1 ? g(0, 'son', 'daughter', 'child') : g(v - 2, 'grandson', 'granddaughter', 'grandchild');
  if (u === 1 && v === 1) return g(0, 'brother', 'sister', 'brother or sister'); if (v === 1) return g(u - 2, 'uncle', 'aunt', 'aunt or uncle') + side; if (u === 1) return g(v - 2, 'nephew', 'niece', 'niece or nephew');
  const c = Math.min(u, v) - 1, r = Math.abs(u - v); return `${half ? 'half ' : ''}${ord(c)} cousin${r ? `, ${times(r)} removed` : ''}`;
}
const guest = k => k === 'You' ? 'The museum starts with ' + refName() : /^Your /.test(k) ? `${refName()}'s ${k.slice(5)}` : cous(k) ? `${refName()}'s ${k.replace(/^Half/, 'half')}` : k;
const memo = new Map();
export function kin(p) {
  if (who.me || !p.kin0) return p.kin0; if (memo.has(p.id)) return memo.get(p.id); let k = null;
  if (who.links.some(l => l.how === 'self' && l.p === p.id)) k = 'You'; else { const m = common(who.roots, roots(p)); if (m && (m.u || m.v)) k = 'Your ' + word(m, sex(p)); }
  if (!k) for (const l of who.links) if (l.how === 'wed') { const q = P.get(l.p), h = sex(q) === 'm' ? 'husband' : sex(q) === 'f' ? 'wife' : 'spouse'; if (q === p) k = 'Your ' + h; else { const m = common(roots(q), roots(p)); if (m) k = `Your ${h}'s ${word(m, sex(p))}`; } if (k) break; }
  k ??= guest(p.kin0); memo.set(p.id, k); return k;
}
export const up = p => { if (who.me) return /^p\d/.test(p.id) ? bin(p.n).length - 1 : -1; if (kin(p) === 'You') return 0; const m = common(who.roots, roots(p)); return m && !m.v ? m.u : -1; };          // how many generations above the visitor, or -1
const short = p => kin(p).split(',')[0], low = s => s.replace(/^(You|Your|The)\b/, c => c.toLowerCase());
// {p2} your father · {p2's} your father's · {me} you or the first name · {me's} your
export function fill(t, title) {
  t = t.replace(/\{(\w+)('s)?\}/g, (_, i, s) => { if (i === 'me') return who.full ? s ? 'your' : 'you' : refName() + (s ? "'s" : ''); const k = low(short(P.get(i))); return s ? k === 'you' ? 'your' : k + "'s" : k; }).replace(', you,', '').replace(/(^|[.!?] )([a-z])/g, (_, a, b) => a + b.toUpperCase());
  return title ? t.replace(/(^|[ -])([a-z])/g, (_, a, b) => a + b.toUpperCase()) : t;
}
function life(p) {
  const t = p.life0; if (who.me || !t) return t; const o = W?.lives?.[p.id]; if (o) return kin(p) === 'You' ? '' : fill(o);
  return t.replace(/Both of you come down from (\*\*.+?\*\* \(.*?\)), your .+?\. From there/, (_, r) => { const q = N.get(p.root); if (!q) return _; const m = common(who.roots, roots(q)); return `${m && !m.v ? 'Both of you' : refName() + ' and this cousin both'} come down from ${r}, ${kin(q).replace(/^You/, 'you')}. From there`; });
}
export function take(v) {                                  // v: { name, links: [{ p, how }] }
  who.name = v?.name || ''; who.links = (v?.links || []).filter(l => P.has(l.p)); who.asked = !!v; who.me = who.links.some(l => l.how === 'self' && l.p === ref.id); who.roots = []; memo.clear();
  for (const l of who.links) { const p = P.get(l.p), g = HOW.find(h => h[0] === l.how)?.[2]; if (l.how === 'self') who.roots.push(...roots(p)); else if (g) who.roots.push(...roots(p).map(r => ({ ...r, d: r.d + g, ...(g === 1 ? { sd: sex(p) } : {}) }))); else if (l.how === 'sib') who.roots.push(...parents(p)); else if (l.how === 'niece') who.roots.push(...parents(p).map(r => ({ ...r, d: r.d + 1 }))); }
  const f = N.get(2), m = N.get(3); who.full = who.me || !!(f && m && common(who.roots, roots(f))?.v === 0 && common(who.roots, roots(m))?.v === 0);
}
const nums = p => /^p\d/.test(p.id) ? [p.n, ...(p.also || [])].map(Number) : /^s\d/.test(p.id) ? [+p.id.slice(1)] : p.root ? [p.root] : [], mineOf = t => who.roots.filter(r => r.t === t);
// The way down from an ancestor (or from the ancestor a cousin shares) to the visitor: t which tree, n the ancestor's number, v the number the visitor joins at, d how many steps the visitor is below v.
export function line(p) {
  const t = p.id[0] === 's' ? 's' : 'p', N_ = nums(p); if (!N_.length) return null; let b = null; for (const n of N_) for (const r of mineOf(t)) if (bin(n).startsWith(bin(r.n))) { const c = bin(n).length - bin(r.n).length + r.d; if (!b || c < b.c) b = { t, n, v: r.n, d: r.d, c, mine: true }; }
  if (b) return b; if (t === 'p' && who.roots.length && /^Your /.test(kin(p))) return null; return { t, n: N_[0], v: 1, d: 0, mine: false };
}
// Whose tree hangs on the wall: n the person at the foot, or (virtual) the child of couple 2n and 2n+1 who has no number of their own.
export function base(t) {
  const L = mineOf(t).sort((a, b) => a.d - b.d || a.n - b.n); for (const r of L) if (r.d && r.n % 2 === 0 && L.some(q => q.n === r.n + 1 && q.d === r.d)) return { n: r.n / 2, d: r.d - 1, mine: true, virtual: true };
  return L.length ? { n: L[0].n, d: L[0].d, mine: true, virtual: false } : { n: 1, d: 0, mine: false, virtual: false };
}
export const save = v => { store?.setItem('fm.who', JSON.stringify(v)); take(v); };
export const guess = t => { const w = t.toLowerCase().replace(/[^\p{L} ]/gu, '').split(/\s+/).filter(Boolean); if (w.length < 2) return []; return [...P.values()].filter(p => /living/.test(p.y) || p === ref).filter(p => { const n = p.name.toLowerCase().replace(/[^\p{L} ]/gu, '').split(/\s+/); return w[0] === n[0] && w.at(-1) === n.at(-1); }); };
export function init(people, numbers, config, rooms) {
  P = people; N = numbers; C = config; W = C.visitors; ref = P.get(W?.me) || N.get(1) || P.values().next().value;
  for (const p of P.values()) { p.kin0 = p.kin; p.life0 = p.life; Object.defineProperty(p, 'kin', { get: () => kin(p) }); Object.defineProperty(p, 'life', { get: () => life(p) }); }
  for (const r of rooms) { const o = W?.rooms?.[r.id]; if (!o) continue; for (const k of ['title', 'text']) if (o[k]) { const a = r[k]; Object.defineProperty(r, k, { get: () => who.me ? a : fill(o[k], k === 'title') }); } }
  let v = null; try { v = JSON.parse(store?.getItem('fm.who')); } catch { } take(v);
}
export const voice = id => !who.me && id.startsWith('room_') && W?.rooms?.[id.slice(5)] ? id + '_x' : id;                     // these rooms were read twice, once for the owner of the tree and once for everybody else
