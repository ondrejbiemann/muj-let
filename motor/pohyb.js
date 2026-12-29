// Pohyb letadla ve skutečném světě: 1 m scény = 2 m ve skutečnosti (vodorovně), výšky krát 0,8.
const lim = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { const t = lim((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const KZ = 54, VS = .8; const VR = 130, VL = 122, T0 = 10.4, TD = 12, PI2 = Math.PI * 2;
const mod = (x) => { const y = ((x % PI2) + PI2) % PI2; return y > PI2 - 1e-6 ? 0 : y; };
// vodorovně: rovně z dráhy, zatáčka, přímo k cíli, zatáčka, rovně na dráhu
const trat = ({ LS, aA, aB, sA, sB, cA, cB }) => {
  const Rt = Math.min(7000, LS * .11), s1 = Math.min(7600, sA + LS * .12), s2 = sB - Math.min(11400, LS * .16), d = (h) => [Math.cos(h), Math.sin(h)], n = (h) => [-Math.sin(h), Math.cos(h)], pl = (p, q, k) => [p[0] + q[0] * k, p[1] + q[1] * k];
  const p0 = pl([0, 0], d(aA), sA - cA), p1 = pl([0, 0], d(aA), s1 - cA), p2 = pl([LS, 0], d(aB), s2 - cB); let nej = null;
  for (const a of [1, -1]) for (const b of [1, -1]) { const c1 = pl(p1, n(aA), a * Rt), c2 = pl(p2, n(aB), b * Rt), x = c2[0] - c1[0], y = c2[1] - c1[1], l = Math.hypot(x, y), q = (a - b) * Rt / l; if (Math.abs(q) > 1) continue; const t = Math.atan2(y, x) + Math.asin(q), w1 = mod(a * (t - aA)), w2 = mod(b * (aB - t)), L = Math.sqrt(Math.max(0, l * l - ((a - b) * Rt) ** 2)), u = Rt * (w1 + w2) + L; if (!nej || u < nej.u) nej = { u, S: [[s1 - sA, 0], [Rt * w1, a / Rt], [L, 0], [Rt * w2, b / Rt], [sB - s2, 0]] }; }
  let p = p0, h = aA, D = 0; const S = nej.S.map(([L, k]) => { const o = { D, L, k, p, h }; D += L; p = bod_(o, L); h += k * L; return o; }); return { S, L: D, Rt };
};
const bod_ = (o, x) => { if (!o.k) return [o.p[0] + Math.cos(o.h) * x, o.p[1] + Math.sin(o.h) * x]; const a = o.h + o.k * x; return [o.p[0] + (Math.sin(a) - Math.sin(o.h)) / o.k, o.p[1] - (Math.cos(a) - Math.cos(o.h)) / o.k]; };
// ---------- pojíždění: od gatu na dráhu a z dráhy ke gatu, v soustavě letiště (s podél dráhy, c vpravo)
export const PZ = 20, gate = (j, z) => j ? { s: 23506, m: 23538 } : z > 0 ? { s: 630, m: 662 } : { s: 654, m: 622 }, SB = 23726, VT = 14;
const pojezd = (casti, v0) => { // casti = [[délka, křivost, nejvyšší rychlost, couvání, pauza po úseku]]
  let p = casti.p, h = casti.h, D = 0; const S = casti.map(([L, k, vm, zp = 0, pz = 0]) => { const o = { D, L, k, p, h, vm, zp, pz }; D += L; p = bod_(o, L); h += k * L; if (pz && zp) h -= Math.PI; return o; });
  const n = Math.ceil(D / .5), v = new Float64Array(n + 1), w = new Uint8Array(n + 1); { let j = 0; for (let i = 0; i <= n; i++) { const x = i / n * D; while (j < S.length - 1 && x > S[j].D + S[j].L) j++; w[i] = j; v[i] = S[j].vm; } } for (let j = 0; j < S.length; j++) if (S[j].pz) v[Math.min(n, Math.round((S[j].D + S[j].L) / D * n))] = 0; v[0] = v0; v[n] = 0;
  const a = 4.2, b = 3.4, d = D / n; for (let i = 1; i <= n; i++) v[i] = Math.min(v[i], Math.sqrt(v[i - 1] ** 2 + 2 * a * d)); for (let i = n - 1; i >= 0; i--) v[i] = Math.min(v[i], Math.sqrt(v[i + 1] ** 2 + 2 * b * d)); v[0] = v0;
  return { S, D, n, d, v, w };
};
const casPoj = (q, pred, po, z = 1) => { const h = .05, X = [], V = []; let t = 0, x = 0; const cek = (s, x) => { for (let i = 0; i < s / h; i++) { X.push(x); V.push(0); } }; cek(pred, 0); let i = 0, zb = 0, T = [0]; for (let i = 0; i < q.n; i++) { T.push(T[i] + 2 * q.d / Math.max(.25, q.v[i] + q.v[i + 1])); }
  let off = 0, j = 0; const kon = q.S.filter((o) => o.pz && o.D + o.L < q.D - 1).map((o) => [Math.round((o.D + o.L) / q.D * q.n), o.pz]); for (let t = 0; t < T[q.n]; t += h) { while (i < q.n - 1 && T[i + 1] < t) { i++; if (kon.length && i >= kon[0][0]) cek(kon.shift()[1], i * q.d); } const f = (t - T[i]) / (T[i + 1] - T[i]); X.push((i + lim(f)) * q.d); V.push(mix(q.v[i], q.v[i + 1], lim(f))); } cek(po, q.D);
  const n = X.length - 1, kde = (t) => { const y = lim(t / h, 0, n), i = Math.min(n - 1, Math.floor(y)), x = X[i] + (X[i + 1] - X[i]) * (y - i); let k = q.S.length - 1; while (k && x < q.S[k].D - 1e-9) k--; const o = q.S[k], g = o.h + o.k * (x - o.D); const w = bod_(o, x - o.D); return { p: [w[0], w[1] * z], h: (g - (o.zp ? Math.PI : 0)) * z, V: V[i] + (V[i + 1] - V[i]) * (y - i), zp: o.zp, x }; };
  return { T: n * h, kde, D: q.D, S: q.S, pred, po }; };
// z = -1: terminál vlevo od dráhy (krajina odletu je otočená)
export const pojizdeni = (z) => { const o = Math.PI / 2, x = (67 - 100 * (1 - Math.SQRT1_2)) / Math.SQRT1_2, A = (R, z, u = 1) => [R * o * u, z / R], a = [[58, 0, 9, 1], [...A(30, 1), 7.5, 1, 2.6], [70, 0, 17], [...A(50, 1, .5), 16], [x, 0, 24], [...A(50, -1, .5), 18], [0, 0, 34], [...A(30, 1), 12], [113, 0, 20], [...A(32, 1), 12], [33, 0, 14]];
  const G0 = gate(0, z), G1 = gate(1, 1); a.p = [G0.s, 330]; a.h = 3 * o; const dl = 2 * 50 * Math.SQRT1_2 + x * Math.SQRT1_2; a[6][0] = G0.s + 30 - 70 - dl - 135;
  const b = [[40, 0, 14], [...A(34, 1), 12], [111, 0, 20], [...A(30, 1), 12], [20, 0, 18], [...A(50, -1, .5), 16], [x, 0, 20], [...A(50, 1, .5), 16], [23750 - dl - G1.s - 30, 0, 18], [...A(30, -1), 11], [58, 0, 9]]; b.p = [SB, 0]; b.h = 0; return { ODJ: casPoj(pojezd(a, 0), 4.2, 1.4, z), DOJ: casPoj(pojezd(b, VT), 0, 5) }; };
// pojíždění po skutečné trase: úseky z letiste3d.js
export const pojizdeniPo = (a, b) => { const v = pojizdeni(1), ODJ = a ? casPoj(pojezd(a, 0), 4.2, 1.4, 1) : v.ODJ, DOJ = b ? casPoj(pojezd(b, VT), 0, 5) : v.DOJ; return { ODJ, DOJ, sA: ODJ.kde(ODJ.T).p[0], sB: b ? b.p[0] : SB }; };
export function let_({ LS = 1115e3, aA = 0, aB = 0, sA = 170, sB = SB, cA = 810, cB = 23350, zrc = 1, poj = null, ft = 0 } = {}) {
  const { ODJ, DOJ } = poj || pojizdeni(zrc), konO = (() => { const o = ODJ.S[ODJ.S.length - 1]; return -PI2 * Math.round((o.h + o.k * o.L) / PI2); })();
  const T = trat({ LS, aA, aB, sA, sB, cA, cB }), naj = (D) => { let i = T.S.length - 1; while (i && D < T.S[i].D) i--; return T.S[i]; }, kde = (D) => { const o = naj(D); return bod_(o, D - o.D); }, kurz = (D) => { const o = naj(D); return o.h + o.k * (D - o.D); };
  const kap = (y) => mix(.30, .37, sm(2500, 9000, y)), S1 = (x) => x >= 1 ? 1 : x <= 0 ? 0 : x - Math.sin(PI2 * x) / PI2;
  // svisle: odlet v čase dopředu, přílet v čase pozpátku; sklon je pořád mírný, letadlo hlavně letí dopředu
  const svisle = (Hc, od) => { const h = .04, vz = od ? 0 : VT, X = [0], Y = [0], V = [vz], G = [0]; let x = 0, y = 0, t = 0; const v0 = od ? VR : VL, tv = od ? 11.5 : 13, tz = od ? T0 : TD;
    while (t < 900) { const g0 = od ? mix(.155, .125, sm(900, 4500, y)) : mix(.078, .125, sm(650, 2600, y)), zb = (Hc - y) / (.28 * Hc), g = g0 * sm(0, od ? 7 : 5.5, t - tz) * (zb < 1 ? Math.sqrt(Math.max(0, zb)) : 1), v = Math.pow(Math.pow(vz + (v0 - vz) * S1((t + h / 2) / tv), 4) + Math.pow(kap(y) * y, 4), .25); x += v * h; y += g * v * h; t += h; X.push(x); Y.push(y); V.push(v); G.push(g); if (Hc - y < Hc * 2e-5) { y = Hc; break; } } Y[Y.length - 1] = Hc; return { h, X, Y, V, G, T: t, n: X.length - 1, L: x, Hc }; };
  const hlad = (ft) => ft * .3048 * VS; let O, P; if (!ft) ft = 37000; for (; ft > 5000; ft -= 1000) { O = svisle(hlad(ft), 1); P = svisle(hlad(ft), 0); if (O.L + P.L < T.L * .86) break; }
  const Lc = T.L - O.L - P.L, Vc = kap(O.Hc) * O.Hc, Tc = Lc / Vc; let zdvih = null;
  const cti = (q, a, t) => { const i = Math.min(q.n - 1, Math.floor(t / q.h)), f = lim(t / q.h - i); return q[a][i] + (q[a][i + 1] - q[a][i]) * f; };
  const zd = (D) => { if (!zdvih) return 0; const x = lim(D / T.L) * (zdvih.length - 1), i = Math.min(zdvih.length - 2, Math.floor(x)); return zdvih[i] + (zdvih[i + 1] - zdvih[i]) * (x - i); };
  const tn = (D) => { const n = 12, w = 2600; let h = 0, k = 0; for (let i = 0; i < n; i++) { const x = lim(D + (i + .5 - n / 2) / n * 2 * w, 0, T.L); h += kurz(x); k += naj(x).k; } return [h / n, k / n * T.Rt]; };
  // pojíždění: v = -20..0 od gatu, 200..220 ke gatu
  const nazemi = (v) => { const od = v < 0, q = od ? ODJ : DOJ, t = od ? (v + PZ) / PZ * q.T : (v - 200) / PZ * q.T, b = q.kde(t), a = od ? aA : aB, c0 = od ? cA : cB, x = b.p[0] - c0, y = b.p[1], c = Math.cos(a), s = Math.sin(a), ot = od ? (poj ? konO : -PI2 * zrc) : 0; let hk = 0; for (let i = 0; i < 14; i++) hk += q.kde(lim(t + (i - 6.5) / 6.5 * 2.3, 0, q.T)).h; hk = hk / 14 + ot;
    const most = od ? 1 - sm(.4, 3.6, t) : sm(q.T - 4.4, q.T - .9, t); let tah = null; if (od) { const te = q.S[1].D + q.S[1].L; tah = b.zp || b.x < te - .01 ? { p: b.p, h: b.h, k: 0 } : null; if (!tah) { let tz = t, i = 0; while (i++ < 400 && tz > 0 && q.kde(tz).x > te - .01) tz -= .1; const e = q.kde(tz); tah = { p: e.p, h: e.h, k: Math.max(0, t - tz) }; } }
    return { od, D: od ? 0 : T.L, t: 0, V: b.V, g: 0, hp: 0, p: [(od ? 0 : LS) + x * c - y * s, x * s + y * c], h: a + b.h + ot, hk: a + hk, naklon: 0, zvedani: 0, s: b.p[0], c: b.p[1], a, rozjezd: 45 / 270 * Math.tanh(Math.abs(b.V) / 16.5), zem: true, most, tah, pojizdi: b.zp ? 'vytlacuje' : b.V > .2 || (t > 6 && t < q.T - 5) ? 'jede' : 'stoji' }; };
  const bod = (v) => { if (v < 0 || v > 200) return nazemi(lim(v, -PZ, 200 + PZ)); let D, y, V, g, t, Yz; const od = v < 100;
    if (v < KZ) { t = v / KZ * O.T; D = cti(O, 'X', t); y = cti(O, 'Y', t); V = cti(O, 'V', t); g = cti(O, 'G', t); } else if (v > 200 - KZ) { t = (200 - v) / KZ * P.T; D = T.L - cti(P, 'X', t); y = cti(P, 'Y', t); V = cti(P, 'V', t); g = -cti(P, 'G', t); } else { t = 999; D = O.L + Lc * (v - KZ) / (200 - 2 * KZ); y = O.Hc; V = Vc; g = 0; }
    const z = zd(D), e = 400; Yz = y + z; if (z > .5) g += (zd(D + e) - zd(D - e)) / 2 / e; const p = kde(D), [hk, na] = tn(D), a = od ? aA : aB, x = p[0] - (od ? 0 : LS), c = Math.cos(a), s = Math.sin(a);
    const na_ = od ? mix(.12 * sm(T0 - 1.8, T0 + 1.4, t), Math.atan(g) + .035, sm(T0 + 1, T0 + 10, t)) : mix(.075 * sm(TD - 2.6, TD + .3, t), Math.atan(g) * .55 + .05, sm(TD + .6, TD + 8, t));
    return { od, D, t, V, g, hp: Yz, p, h: kurz(D), hk, naklon: na * .33, zvedani: na_, s: (od ? cA : cB) + x * c + p[1] * s, c: -x * s + p[1] * c, a, rozjezd: lim(V / (od ? VR : VL)), zem: od ? t < T0 : t < TD }; };
  const tempo = (v) => v < 0 ? PZ / ODJ.T : v >= 200 ? PZ / DOJ.T : v < KZ ? KZ / O.T : v > 200 - KZ ? KZ / P.T : (200 - 2 * KZ) / Tc;
  const vyska = (y) => y * (2 - .75 * sm(0, 3000, y)); // údaj v metrech nad letištěm
  // podíl skutečného času (rychlost podle výšky) pro v = 0..200 po desetinách
  const casy = (kO = .06, kP = .035) => { const o = [0]; let s = 0, D0 = 0; for (let i = 1; i <= 2000; i++) { const b = bod(i / 10), b0 = bod(i / 10 - .05); s += (b.D - D0) * 2 / ((270 + 590 * Math.sqrt(lim(vyska(b0.hp) / 11300))) / 3.6); D0 = b.D; o.push(s); } const z = PZ * 10; return Array.from({ length: 2001 + 2 * z }, (_, i) => i < z ? i / z * kO : i > 2000 + z ? 1 - kP + (i - 2000 - z) / z * kP : kO + o[i - z] / o[2000] * (1 - kO - kP)); };
  return { T, O, P, Lc, Tc, Hc: O.Hc, bod, tempo, vyska, casy, kde, LS, aA, aB,
    // zem[i] = nejvyšší terén (výška ve scéně nad úrovní letiště) v rovnoměrných bodech trasy: kde by let šel moc nízko, plynule ho zvedne
    teren(zem) { const n = zem.length, dx = T.L / (n - 1), vy = (D) => { const q = D < O.L ? [O, D] : D > T.L - P.L ? [P, T.L - D] : null; if (!q) return O.Hc; let a = 0, b = q[0].n; while (b - a > 1) { const m = (a + b) >> 1; if (q[0].X[m] <= q[1]) a = m; else b = m; } return q[0].Y[a]; };
      let z = Float64Array.from(zem, (g, i) => { const D = i * dx, r = Math.min(D, T.L - D); return Math.max(0, g + mix(-200, 420, sm(3000, 13000, r)) - vy(D)); }); const w = Math.ceil(5000 / dx), m = new Float64Array(n); for (let i = 0; i < n; i++) for (let j = Math.max(0, i - w); j <= Math.min(n - 1, i + w); j++) if (z[j] > m[i]) m[i] = z[j];
      let a = m; const w2 = Math.max(1, Math.round(w * .55)); for (let k = 0; k < 3; k++) { const b = new Float64Array(n); let s = 0; const g = (i) => a[lim(i, 0, n - 1)]; for (let i = -w2; i <= w2; i++) s += g(i); for (let i = 0; i < n; i++) { b[i] = s / (2 * w2 + 1); s += g(i + w2 + 1) - g(i - w2); } a = b; } for (let i = 0; i < n; i++) { const D = i * dx, k = Math.max(0, D < T.L / 2 ? (D - 1000) * .2 : (T.L - D - 1100) * .13); if (a[i] > .01) a[i] = k <= 0 ? 0 : k * (1 - Math.exp(-a[i] / k)); } zdvih = Math.max(...a) > 1 ? a : null; // u dráhy se nezvedá
       return Math.max(...a); } };
}
