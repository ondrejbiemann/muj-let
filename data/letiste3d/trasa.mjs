// Vypíše trasy pojíždění, jak je spočítá motor (uzly sítě i skutečný pohyb letadla), pro kontrolu obrázkem.
// Použití z kořene projektu: node data/letiste3d/trasa.mjs ARN > trasa.json ; python data/letiste3d/trasa.py trasa.json obrazek.png
import fs from 'fs'; import { konce, letiste3d, cestaOdlet, cestaPrilet } from '../../motor/letiste3d.js';
const h = (k) => [...k].reduce((t, c, i) => t + (i * 7 + 1) * c.charCodeAt(0), 0), k = process.argv[2], ap = JSON.parse(fs.readFileSync(`app/real/${h(k) % 40}.json`))[k];
const bod = (o, x) => { if (!o.k) return [o.p[0] + Math.cos(o.h) * x, o.p[1] + Math.sin(o.h) * x]; const a = o.h + o.k * x; return [o.p[0] + (Math.sin(a) - Math.sin(o.h)) / o.k, o.p[1] - (Math.cos(a) - Math.cos(o.h)) / o.k]; };
const O = []; for (const dr of konce(ap)) for (const odlet of [true, false]) { const a0 = odlet ? 60 : 22600, Q = letiste3d(ap, dr, { a0, odlet, typ: { pul: 18, b: 18 }, gate: process.argv[3] || '', mez: odlet ? [-1040, 7500] : [16850, 27700] }); if (!Q.trasa) continue;
  const u = [Math.sin(dr.h * Math.PI / 180), Math.cos(dr.h * Math.PI / 180)], W = ([s, c]) => [+((s - a0) * u[0] + c * u[1] + dr.a[0]).toFixed(1), +((s - a0) * u[1] - c * u[0] + dr.a[1]).toFixed(1)];
  const z = odlet ? cestaOdlet(Q, a0) : cestaPrilet(Q, a0); let p = z.p, hh = z.h; const pts = [W(p)]; for (const [L, kk, vm, zp = 0, pz = 0] of z) { const n = Math.max(1, Math.ceil(L / 3)); for (let i = 1; i <= n; i++) pts.push(W(bod({ k: kk, p, h: hh }, L * i / n))); p = bod({ k: kk, p, h: hh }, L); hh += kk * L; if (pz && zp) hh -= Math.PI; }
  O.push({ k, n: dr.n, odlet, st: Q.st.n, stred: W(Q.st.stred), tr: Q.trasa.map(W), po: pts }); }
console.log(JSON.stringify(O));
