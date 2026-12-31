// The name plates and name sheets are painted into each room's picture sheet for the owner of the tree. For any other visitor they are painted again here, with that visitor's words.
import { D, P } from './data.js'; import { who } from './who.js';
const DOT = { proven: '#2f7d4f', probable: '#2d5f9e', possible: '#c98a1b' }, C = 'Caslon,serif', A = 'Atkinson,sans-serif';
const wrap = (g, t, w) => { const o = []; let c = ''; for (const x of t.split(' ')) { const q = (c + ' ' + x).trim(); if (g.measureText(q).width <= w || !c) c = q; else { o.push(c); c = x; } } if (c) o.push(c); return o; };
function plate(g, p, x, y, w, h) {
  g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.fillStyle = '#f4f0e6'; g.fillRect(x, y, w, h); const m = h * .16; g.textBaseline = 'middle'; g.textAlign = 'left'; let s = h * .34; const f = (t, a, b, lim, low, col, yy) => { do { g.font = a.replace('$', s); if (g.measureText(t).width <= lim || s <= low) break; s *= .94; } while (1); g.fillStyle = col; g.fillText(t, x + m, y + yy); };
  f(p.name, `bold $px ${C}`, 0, w - 2 * m - h * .2, h * .17, '#241c12', h * .3); s = h * .235; f([p.y, p.kin].filter(Boolean).join(' · '), `$px ${A}`, 0, w - 2 * m, h * .13, '#4d4333', h * .7); if (DOT[p.st]) { const r = h * .07; g.fillStyle = DOT[p.st]; g.beginPath(); g.arc(x + w - m - r, y + h * .16 + r, r, 0, 7); g.fill(); } g.restore();
}
export function sheet(g, p, x, y, W, H) {                  // a person of whom no picture is known
  g.save(); g.translate(x, y); g.beginPath(); g.rect(0, 0, W, H); g.clip(); g.textBaseline = 'top'; const m = W * .08, line = (t, f, col, yy, w, lh) => { g.font = f; g.fillStyle = col; g.textAlign = 'center'; for (const l of wrap(g, t, w)) { g.fillText(l, W / 2, yy); yy += lh; } return yy; };
  g.fillStyle = '#efe6cf'; g.fillRect(0, 0, W, H); g.strokeStyle = '#8d7a55'; g.lineWidth = Math.max(1, W / 160); g.strokeRect(m * .6, m * .6, W - 1.2 * m, H - 1.2 * m); let q = H * .2, s; for (s of [.115, .1, .085, .07]) { g.font = `${W * s}px ${C}`; if (wrap(g, p.name, W - 2.6 * m).length <= 4) break; }
  q = line(p.name, `${W * s}px ${C}`, '#2a2118', q, W - 2.6 * m, W * s * 1.22) + H * .02; g.fillStyle = '#8d7a55'; g.fillRect(W * .38, q, W * .24, Math.max(1, W / 200)); q += H * .035; q = line(p.y || '', `italic ${W * .068}px ${C}`, '#5a4a33', q, W, W * .115); line(p.kin, `${W * .052}px ${C}`, '#5a4a33', q, W - 3 * m, W * .068); line('No picture is known', `italic ${W * .043}px ${C}`, '#8d7a55', H - m * 2.1, W, 1); g.restore();
}
export function relabel(t, room) {                         // t: the room's sheet as a texture, just loaded
  const A = D.art[room.id]; if (!A || !t.image?.width) return t; if (who.me && !t.userData.base) return t; const b = t.userData.base ??= t.image, c = document.createElement('canvas'), k = b.width / A.w; c.width = b.width; c.height = b.height; const g = c.getContext('2d'); g.drawImage(b, 0, 0);
  if (!who.me) { g.setTransform(k, 0, 0, -k, 0, c.height); for (const h of room.hang) { const p = P.get(h.p), r = A.r[h.id]; if (!p || !r) continue; if (p.kin === p.kin0) continue; if (h.t === 'sheet') sheet(g, p, ...r[0]); else if (r[1]) plate(g, p, ...r[1]); } }
  t.image = c; t.needsUpdate = true; return t;
}
