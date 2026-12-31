import { init } from './who.js';
// Reads the museum's data files and answers questions about them. Nothing here knows whose family it is.
export const Q = new URLSearchParams(location.search);
export const phone = Q.has('phone') || (matchMedia('(pointer:coarse)').matches && Math.min(screen.width, screen.height) < 900);
const weak = () => {                                      // a computer with only basic graphics starts on the light setting; the menu can change it
  if ((navigator.deviceMemory || 8) < 8) return true;
  try { const g = document.createElement('canvas').getContext('webgl2'), x = g?.getExtension('WEBGL_debug_renderer_info'), n = g ? String(g.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : g.RENDERER)) : ''; g?.getExtension('WEBGL_lose_context')?.loseContext();
    return !g || /swiftshader|basic render|llvmpipe/i.test(n) || /intel/i.test(n) && !/\barc\b/i.test(n) || /radeon\(tm\) (vega \d+ |r\d )?graphics/i.test(n) || /radeon (vega \d+ )?graphics/i.test(n); } catch { return false; }
};
export const quality = Q.get('q') || localStorage.getItem('fm.quality') || (phone || weak() ? 'low' : 'high');
export const D = { config: null, layout: null, content: null, mats: null, art: null, voices: {}, views: {} };
export const P = new Map(), S = new Map(), R = new Map(), N = new Map(), HUNG = new Map();   // people by id, stories by id, rooms by id, people by number, where each hangs
const get = async (u, opt) => { const r = await fetch(u); if (!r.ok) { if (opt !== undefined) return opt; throw new Error(u + ' ' + r.status); } return r.json(); };
export async function loadData() {
  [D.config, D.layout, D.content, D.mats, D.art, D.voices, D.views] = await Promise.all([get('config.json'), get('assets/data/layout.json'), get('assets/data/content.json'), get('assets/data/mats.json'), get('assets/data/art.json'), get('assets/voices/voices.json', {}), get('assets/views/views.json', {})]);
  for (const p of D.content.people) { P.set(p.id, p); if (p.n != null && !N.has(p.n)) N.set(p.n, p); }
  for (const s of D.content.stories) S.set(s.id, { id: s.id, t: s.t, sub: s.sub || '', x: s.x, src: s.src || '', of: s.of || [], isNew: false });
  for (const s of D.layout.stories2 || []) S.set(s.id, { id: s.id, t: s.title, sub: [s.place, s.year].filter(Boolean).join(', '), x: s.told, src: (s.sources || []).join('; '), of: [...(s.who || []), ...(s.n || []).map(n => N.get(n)?.id).filter(Boolean)], isNew: s.new, st: s.status });
  for (const r of D.layout.rooms) { R.set(r.id, r); r.H = r.style === 'greathall' ? 4.6 : r.h; for (const h of r.hang) { h.room = r; if (!HUNG.has(h.p)) HUNG.set(h.p, []); HUNG.get(h.p).push(h); } }
  for (const l of HUNG.values()) l.sort((a, b) => b.big - a.big); init(P, N, D.config, D.layout.rooms);
}
export const plain = t => (t || '').replace(/\[([^\]]*)\]\([^)]*\)/g, '$1').replace(/\s*\((?:[^()]*\bS\d{4}\b[^()]*)\)/g, m => { const k = m.replace(/,?\s*\bS\d{4}(?:\s*,\s*p+\.\s*[\d-]+)?\b/g, '').replace(/[();,\s]/g, ''); return k.length > 14 ? m.replace(/,?\s*\bS\d{4}\b/g, '') : ''; }).replace(/[*#`_]/g, '').replace(/\(\s*[,;]?\s*\)/g, '').replace(/ +([.,;])/g, '$1').trim();
const esc = s => s.replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]);
export function html(md) {                                 // the small part of markdown the lives use
  let out = '', list = false; const inl = s => esc(s).replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>').replace(/\*([^*]+)\*/g, '<i>$1</i>').replace(/`([^`]+)`/g, '$1').replace(/\[([^\]]+)\]\((https?:[^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>').replace(/\s*\(((?:S\d{4})(?:[,;] ?[^()]*)?)\)/g, '<sup title="Source $1">$1</sup>').replace(/(^|[\s(])(https?:\/\/[^\s<)]+)/g, '$1<a href="$2" target="_blank" rel="noopener">link</a>');
  for (const l of (md || '').split('\n')) {
    const li = /^\s*[-*] (.*)/.exec(l); if (list && !li) { out += '</ul>'; list = false; }
    if (li) { if (!list) { out += '<ul>'; list = true; } out += `<li>${inl(li[1])}</li>`; } else if (/^#+ /.test(l)) out += `<h3>${inl(l.replace(/^#+ /, ''))}</h3>`; else if (l.trim()) out += `<p>${inl(l)}</p>`;
  }
  return out + (list ? '</ul>' : '');
}
export const STATUS = { proven: ['Proven', 'Records prove this link'], probable: ['Probable', 'The records make this likely'], possible: ['Possible', 'It fits, but is not proven'], unsupported: ['No record yet', 'Nothing has been found to support this'], disproven: ['Shown to be wrong', ''] };
