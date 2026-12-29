// Ověří, že motor se skutečným stáním a dráhou letu najde trasu stejně často jako bez nich. Použití: node data/zem/over.mjs [nejvýš letů na letiště]
import fs from 'fs'; import { vyberDrahu, letiste3d, cestaOdlet, cestaPrilet } from '../../motor/letiste3d.js';
const KR = JSON.parse(fs.readFileSync('app/kraje.json')), N = +process.argv[2] || 12, R = {}, Z = {};
for (let i = 0; i < 40; i++) { Object.assign(R, JSON.parse(fs.readFileSync(`app/real/${i}.json`))); Object.assign(Z, JSON.parse(fs.readFileSync(`app/zem/${i}.json`))); }
let n = 0, sStani = 0, mStani = 0, sDraha = 0, mDraha = 0, bez = 0, bezPred = 0, chyb = 0; const zle = {};
const zkus = (ap, k, j, f) => { const kurz = KR.mame.includes(k) ? (KR.smer[k] + (j || k === 'PRG' ? 0 : 180)) % 360 : undefined, a0 = j ? 22600 : 60, mez = j ? [16850, 27700] : [-1040, 7500], typ = { pul: 18, b: 18 };
  const jed = (chci, misto) => { const dr = vyberDrahu(ap, { kurz, vaha: j ? ap.vp : ap.vo, cil: 90, potreba: 1700, chci }), Q = letiste3d(ap, dr, { a0, odlet: !j, typ, gate: '', misto, mez }), z = Q.trasa && (j ? cestaPrilet(Q, a0) : cestaOdlet(Q, a0)); return { dr, Q, ok: !!(z && z.length && z.every((s) => s.every((x) => Number.isFinite(x)))) }; };
  const m = f[0] != null ? [f[0], f[1]] : undefined, p = jed(); let s = jed(f[4] || undefined, m); if (f[4] && !s.Q.trasa) s = jed(undefined, m); n++; if (!p.ok) bezPred++; if (!s.ok) { bez++; if (p.ok) zle[k] = (zle[k] || 0) + 1; }
  if (f[0] != null) { mStani++; if (s.Q.st && s.Q.st.skut) sStani++; } if (f[4]) { mDraha++; if (s.dr.n === f[4]) sDraha++; } };
for (const [k, z] of Object.entries(Z)) { const ap = R[k]; if (!ap) continue; for (const j of [0, 1]) for (const f of Object.values(z['op'[j]]).slice(0, N)) { try { zkus(ap, k, j, f); } catch (e) { chyb++; zle[k] = (zle[k] || 0) + 1; if (chyb < 4) console.log(k, e.message); } } }
console.log('letů', n, 'bez trasy dřív', bezPred, 'teď', bez, 'chyb', chyb); console.log('skutečné stání použito', sStani, 'z', mStani, '| skutečná dráha použita', sDraha, 'z', mDraha); console.log('horší než dřív:', Object.entries(zle).sort((a, b) => b[1] - a[1]).slice(0, 25).map((x) => x.join(' ')).join(', ') || 'nikde');
