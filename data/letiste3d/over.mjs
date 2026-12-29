// Ověří, že motor na letišti najde trasu od stání na dráhu i zpět. Použití: node data/letiste3d/over.mjs IST BER ...
import fs from 'fs'; import { konce, letiste3d, cestaOdlet, cestaPrilet } from '../../motor/letiste3d.js';
const h = (k) => [...k].reduce((t, c, i) => t + (i * 7 + 1) * c.charCodeAt(0), 0);
for (const k of process.argv.slice(2)) { const ap = JSON.parse(fs.readFileSync(`app/real/${h(k) % 40}.json`))[k]; if (!ap) { console.log(k, 'NEZNAM'); continue; } let ok = 0, n = 0; const P = [];
  for (const dr of konce(ap).slice(0, 2)) for (const odlet of [true, false]) { n++; try { const a0 = odlet ? 60 : 22600, Q = letiste3d(ap, dr, { a0, odlet, typ: { pul: 18, b: 18 }, gate: '', mez: odlet ? [-1040, 7500] : [16850, 27700] }), z = Q.trasa && (odlet ? cestaOdlet(Q, a0) : cestaPrilet(Q, a0)); if (z && z.length && z.every((s) => s.every((x) => Number.isFinite(x)))) ok++; else P.push(dr.n + (odlet ? ' odlet' : ' přílet')); } catch (e) { P.push(dr.n + ' ' + e.message); } }
  console.log(k, ok === n ? 'OK' : 'CHYBA', ok + '/' + n, P.join(', ')); }
