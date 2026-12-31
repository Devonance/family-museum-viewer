// The loading screen: nothing of the museum is shown until it stands complete, with every shader and picture already on the graphics card.
const $ = s => document.querySelector(s); let from = 0;
export function show(title, text) { const l = $('#load'); l.hidden = false; l.classList.remove('gone'); if (title) l.querySelector('h1').textContent = title; if (text) say(text); from = 0; bar(0, true); }
export const say = t => { $('#load p').textContent = t; };
export function bar(f, back) { f = Math.min(1, f); if (f < from && !back) return; from = f; $('#load i').style.width = f * 100 + '%'; $('#load b').textContent = Math.round(f * 100) + '%'; }
export const hide = () => new Promise(f => { const l = $('#load'); l.classList.add('gone'); setTimeout(() => { l.hidden = true; f(); }, 700); });
// Waits for the rooms around the visitor, then draws them once in every direction behind the screen. a and b: which part of the bar this fills.
export async function settle(app, a = 0, b = 1) {
  const W = app.world, t0 = performance.now(), wait = ms => new Promise(f => setTimeout(f, ms)); let late = false; await wait(60);
  for (;;) {
    const L = [...(W.want || new Map())].filter(([, d]) => d <= 2).map(([id]) => W.rooms.get(id)).filter(Boolean), done = L.filter(e => e.state >= 3).length, parts = [app.body.done, app.tree.done, !W.pending], n = L.length + 3, k = L.reduce((s, e) => s + (e.state >= 3 ? 1 : e.state === 2 ? .7 : e.state === 1 ? .25 : 0), 0) + parts.filter(Boolean).length;
    bar(a + (b - a) * .92 * k / n); if (L.length && done === L.length && parts.every(Boolean) && !W.up.length) break; const t = performance.now() - t0; if (t > 25000 && !late) { late = true; say('Still loading. The first visit takes the longest.'); } if (t > 180000) break; await wait(80);
  }
  const { r, scene, cam } = app, q = cam.rotation.clone(), vis = [...W.rooms.values()].filter(e => e.state === 3).map(e => [e, e.group.visible]); for (let i = 0; i < 6; i++) { for (const [e] of vis) e.group.visible = true; cam.rotation.set(0, q.y + i * Math.PI / 3, 0); cam.updateMatrixWorld(); r.render(scene, cam); for (const [e, v] of vis) e.group.visible = v; cam.rotation.copy(q); cam.updateMatrixWorld(); bar(a + (b - a) * (.92 + .013 * (i + 1))); await new Promise(f => requestAnimationFrame(f)); }
  await wait(120); bar(b);
}
