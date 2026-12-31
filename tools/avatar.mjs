// Shrinks the hands (photoreal-hands) and the body (one-light-day) for the web -> assets/models/{hands,body_m,body_f}.glb
import { createRequire } from 'module'; import { pathToFileURL } from 'url'; import path from 'path';
const NX = process.env.NX, imp = async m => import(pathToFileURL(createRequire(path.join(NX, 'x.js')).resolve(m)).href);
const { NodeIO } = await imp('@gltf-transform/core'), { ALL_EXTENSIONS } = await imp('@gltf-transform/extensions'), F = await imp('@gltf-transform/functions'), { MeshoptSimplifier } = await imp('meshoptimizer'), sharp = (await imp('sharp')).default;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS); await MeshoptSimplifier.ready;
const jobs = [[process.env.HANDS || 'source/hands.glb', 'hands', .16, 1024], [(process.env.BODY || 'source') + '/body_masculine.glb', 'body_m', .5, 0], [(process.env.BODY || 'source') + '/body_feminine.glb', 'body_f', .5, 0]];
for (const [src, out, ratio, tex] of jobs) {
  const d = await io.read(src), r = d.getRoot();
  for (const m of r.listMeshes()) for (const p of m.listPrimitives()) for (const t of p.listTargets()) p.removeTarget(t);
  for (const m of r.listMeshes()) m.setWeights([]); for (const n of r.listNodes()) n.setWeights([]);
  for (const a of r.listAnimations()) for (const c of a.listChannels()) if (c.getTargetPath() === 'weights') c.dispose();
  if (out !== 'hands') for (const n of r.listNodes()) if (n.getName() === 'Head') n.dispose();            // you look out of the head
  await d.transform(F.weld(), F.simplify({ simplifier: MeshoptSimplifier, ratio, error: .002 }), F.resample(), F.dedup(), F.prune({ keepAttributes: true }));
  if (tex) await d.transform(F.textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [tex, tex], quality: 82 }));
  await d.transform(F.quantize({ quantizePosition: 14 })); const b = await io.writeBinary(d); (await import('fs')).writeFileSync(`assets/models/${out}.glb`, b);
  console.log(out, (b.length / 1e6).toFixed(2), 'MB', r.listMeshes().map(m => m.getName() + ' ' + m.listPrimitives().reduce((s, p) => s + p.getIndices().getCount() / 3, 0)).join(', '), r.listAnimations().length, 'clips');
}
