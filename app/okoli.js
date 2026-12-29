// Okolí terminálu z OpenStreetMap: chodníky, východy, zastávky, stanice a taxi. Hledá cestu od východu k zastávce a popisuje ji. Metry od počátku letiště, osa y na sever.
window.Okoli = (() => {
  const D = {}, VAHA = [1, 1.7, 1, 2.2, 1.6, 1], JM = { vlak: 'Vlak', metro: 'Metro', tram: 'Tramvaj', bus: 'Autobus', taxi: 'Taxi', lod: 'Loď' }, POR = ['vlak', 'metro', 'tram', 'bus', 'taxi', 'lod'], NA = { vlak: 'na vlak', metro: 'na metro', tram: 'na tramvaj', bus: 'na autobus', taxi: 'na taxi', lod: 'k lodi' };
  // Data jsou ve čtyřech souborech podle součtu kódu letiště, stejně jako lety. Soubor se načte, až když je potřeba.
  const B = {}, balik = (n) => B[n] || (B[n] = fetch(`okoli/${n}.json`).then((r) => r.ok ? r.json() : Promise.reject()).catch(() => { delete B[n]; return null; }));
  const nacti = async (i) => { if (D[i] !== undefined) return D[i]; if (!/^[A-Z]{3}$/.test(i || '')) return null; const b = await balik([...i].reduce((t, c, k) => t + (k * 7 + 1) * c.charCodeAt(0), 0) % 4); if (!b) return null; return D[i] = b[i] ? priprav(b[i]) : null; };
  const cara = (P, q, z) => { for (let i = 0; i < q.length; i += 2) i ? P.lineTo(q[i], q[i + 1]) : P.moveTo(q[i], q[i + 1]); if (z) P.closePath(); };
  function priprav(d) {
    const n = d.u.length / 2, X = new Float32Array(n), Y = new Float32Array(n), S = Array.from({ length: n }, () => []), pe = new Path2D(), pu = new Path2D(), sch = new Path2D(), sp = new Path2D(), ko = new Path2D(), bu = new Path2D(), s8 = new Path2D(), s5 = new Path2D(), ch = new Path2D(); for (let i = 0; i < n; i++) { X[i] = d.u[2 * i] / 10; Y[i] = d.u[2 * i + 1] / 10; }
    for (const c of d.ce) { const t = c[0], k = t & 7, P = k === 3 ? null : k === 4 ? sp : k === 1 ? sch : t & 8 ? pu : pe; for (let i = 1; i < c.length; i++) { const a = c[i], b = c[i + 1]; if (P) i > 1 ? P.lineTo(d.u[2 * a], d.u[2 * a + 1]) : P.moveTo(d.u[2 * a], d.u[2 * a + 1]); if (b == null) break; const L = Math.hypot(X[a] - X[b], Y[a] - Y[b]); S[a].push(b, L, t); S[b].push(a, L, t); } }
    for (const q of d.bu) cara(bu, q, 1); for (const [w, q] of d.si) cara(w === 8 ? s8 : s5, q); for (const q of d.ko || []) cara(ko, q); const te = d.te.map(([n_, k, q]) => { const p = new Path2D(); cara(p, q, 1); cara(ch, q, 1); let sx = 0, sy = 0; for (let i = 0; i < q.length; i += 2) { sx += q[i]; sy += q[i + 1]; } return { n: n_, k, q: q.map((v) => v / 10), p, x: sx / (q.length / 2 || 1) / 10, y: sy / (q.length / 2 || 1) / 10 }; });
    let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; const roz = (x, y) => { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }; for (let i = 0; i < n; i++) roz(X[i], Y[i]); for (const t of te) for (let i = 0; i < t.q.length; i += 2) roz(t.q[i], t.q[i + 1]);
    const za = d.za.map((z, i) => ({ n: 'z' + i, d: z[0], jm: z[1], l: z[2], c: z[3], x: z[4] / 10, y: z[5] / 10, ns: z[6], sm: z[7] || {}, zast: 1 })); for (const z of za) { roz(z.x, z.y); z.nz = stitek(z); }
    return { d, X, Y, S, te, za, vc: d.vc.map(([u, t, lv, hl]) => ({ u, t, lv, hl })), druhy: POR.filter((k) => za.some((z) => z.d === k)), kody: [...new Set(te.filter((t, i) => t.k && d.vc.some((v) => v[1] === i)).map((t) => t.k))].sort(), pam: {},
      A: { ven: 1, ch, bu, s8, s5, pe, pu, sch, sp, ko, te: te.map((t) => [t.n, t.p]), mi: [], le: [], ga: {}, x0: x0 - 60, y0: y0 - 60, w: (x1 - x0 + 120) / 2, h: (y1 - y0 + 120) / 2 } };
  }
  const seznamL = (l) => l.length > 1 ? l.slice(0, -1).join(', ') + ' a ' + l[l.length - 1] : l[0] || '';
  // krátký štítek na mapu a celé jméno do karty
  const stitek = (z) => z.d === 'bus' || z.d === 'tram' ? (z.l.length ? z.l.slice(0, 3).join(', ') + (z.l.length > 3 ? '…' : '') : z.jm || JM[z.d]) : z.d === 'taxi' ? 'Taxi' : z.jm || JM[z.d];
  const jmeno = (z) => z.d === 'taxi' ? `Stanoviště taxi${z.jm ? ' ' + z.jm : ''}` : z.d === 'vlak' ? `Vlaková stanice${z.jm ? ' ' + z.jm : ''}` : z.d === 'metro' ? `Stanice metra${z.jm ? ' ' + z.jm : ''}` : z.d === 'lod' ? `Přístaviště${z.jm ? ' ' + z.jm : ''}` : `Zastávka${z.jm ? ' ' + z.jm : z.d === 'tram' ? ' tramvaje' : ' autobusu'}${z.ns && !(z.jm || '').endsWith(' ' + z.ns) ? ', stanoviště ' + z.ns : ''}`;
  const kratce = (z) => z.d === 'bus' || z.d === 'tram' ? 'Zastávka' + (z.ns ? ' ' + z.ns : '') : JM[z.d];

  // Nejkratší cesty ze zadaných uzlů: Z = [[uzel, počáteční cena], …]. Výsledek se pamatuje podle klíče.
  function pole(O, Z, kl) {
    if (O.pam[kl]) return O.pam[kl]; const n = O.X.length, g = new Float32Array(n).fill(1e9), z = new Int32Array(n).fill(-1), zt = new Uint8Array(n), hv = new Uint8Array(n), H = [], F = [];
    const dej = (i, f) => { let k = H.length; H.push(i); F.push(f); while (k) { const p = (k - 1) >> 1; if (F[p] <= f) break; H[k] = H[p]; F[k] = F[p]; k = p; } H[k] = i; F[k] = f; }, ber = () => { const r = H[0], i = H.pop(), f = F.pop(), L = H.length; if (L) { let k = 0; for (;;) { let c = 2 * k + 1; if (c >= L) break; if (c + 1 < L && F[c + 1] < F[c]) c++; if (F[c] >= f) break; H[k] = H[c]; F[k] = F[c]; k = c; } H[k] = i; F[k] = f; } return r; };
    for (const [u, c] of Z) if (c < g[u]) { g[u] = c; dej(u, c); } while (H.length) { const i = ber(); if (hv[i]) continue; hv[i] = 1; const s = O.S[i]; for (let k = 0; k < s.length; k += 3) { const j = s[k], t = s[k + 2], c = g[i] + s[k + 1] * VAHA[t & 7] + ((t & 7) === 4 ? 4 : 0); if (c < g[j]) { g[j] = c; z[j] = i; zt[j] = t; dej(j, c); } } }
    return O.pam[kl] = { g, z, zt };
  }
  const delky = (P) => { const s = [0]; for (let i = 1; i < P.length; i++) s.push(s[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])); return s; };
  const dal = (F, z) => z.c.reduce((m, c) => Math.min(m, F.g[c]), 1e9);
  // Cesta k zastávce: body, druh každého úseku, metry po silnici a po spojkách, uzel, kde začíná.
  function trasa(O, F, z) { let c = -1; for (const q of z.c) if (F.g[q] < 1e8 && (c < 0 || F.g[q] < F.g[c])) c = q; if (c < 0) return null; const P = [], t = []; let sil = 0, spo = 0, u = c; for (;;) { P.push([O.X[u], O.Y[u]]); const p = F.z[u]; if (p < 0) break; const L = Math.hypot(O.X[u] - O.X[p], O.Y[u] - O.Y[p]), k = F.zt[u] & 7; if (k === 3) sil += L; if (k === 4) spo += L; t.push(F.zt[u]); u = p; } P.reverse(); t.reverse(); const s = delky(P); return { P, t, s, L: s[s.length - 1], sil, spo, v: u, c }; }

  // Co chce řádek z „Jak do města“: druh dopravy a čísla linek prvního úseku cesty.
  const KL = [['taxi', /taxi/i], ['vlak', /vlak|railjet|rychl[ií]k|s-bahn|train|[žz]eleznic|\brer\b/i], ['metro', /metr[oaeu]|u-bahn|subway|underground|podzemk|light rail|\bdlr\b/i], ['tram', /tramvaj|\btram/i], ['bus', /autobus|trolejbus|\bbus|shuttle|coach|kyvadl/i], ['lod', /\blo[dď]|vaporett|trajekt|ferry|\bboat/i]];
  const norm = (x) => String(x).toUpperCase().replace(/[\s.]/g, '');
  function pozadavek(tx) {
    const t = String(tx || '').replace(/\s+(do|na)\s+\S.*$/, '').replace(/\(.*?\)/g, ' '), H = KL.map(([d, r]) => { const m = r.exec(t); return m ? [m.index, d] : null; }).filter(Boolean).sort((a, b) => a[0] - b[0]), d = H[0] ? H[0][1] : '', dalsi = H.find((h) => h[1] !== d), cast = t.slice(0, dalsi ? dalsi[0] : t.length);
    // mek = zkratka z velkých písmen, Airport Express je AE
    const l = cast.split(/[\s,;/]+/).filter((w) => /^([A-Z]{1,3}\d{0,3}[A-Z]?|\d{1,3}[A-Z]?)$/.test(w)).map(norm), zk = (t.match(/(?:[A-ZÀ-Ž][\wÀ-ž]+\s+){1,3}[A-ZÀ-Ž][\wÀ-ž]+/) || [''])[0].split(/\s+/).map((w) => w[0]).join(''), mek = [zk.length > 1 ? norm(zk) : '', ...(/railjet/i.test(t) ? ['RJ', 'RJX'] : [])].filter(Boolean);
    if (d === 'taxi') return { d, l: [], mek: [] }; return d || l.length || mek.length ? { d, l, mek } : null;
  }
  const kolej = (a, b) => a === b || (['vlak', 'metro'].includes(a) && ['vlak', 'metro'].includes(b));
  // Zastávka pro požadavek: napřed podle linky, jinak nejbližší toho druhu. pozn = co k tomu říct, asi = je to jen přibližné.
  function vyber(O, F, q) {
    const T = [...q.l, ...q.mek], sedi = (y, x) => norm(y) === x || (q.mek.includes(x) && x.length > 2 && norm(y).startsWith(x) && /^\d+$/.test(norm(y).slice(x.length))), hit = (z) => T.filter((x) => z.l.some((y) => sedi(y, x))), vzd = (z) => { const v = dal(F, z); return v < 1e8 ? v : 5e4 + Math.hypot(z.x, z.y); }, K = O.za.map((z) => ({ z, h: hit(z), v: vzd(z) })).filter((k) => !q.d || kolej(k.z.d, q.d) || (k.h.length && !['taxi'].includes(k.z.d)));
    const S_ = K.filter((k) => k.h.length && (!q.d || kolej(k.z.d, q.d))).sort((a, b) => b.h.length - a.h.length || a.v - b.v)[0]; if (S_) { const z = S_.z, jl = z.l.filter((y) => S_.h.some((x) => sedi(y, x))), sm = jl.map((y) => z.sm[y] || []), smer = sm.length && sm.every((x) => x.length === 1 && x[0] === sm[0][0]) ? sm[0][0] : ''; return { z, asi: 0, pozn: `Jede odsud linka ${seznamL(jl).replace(/ a (?=[^ ]+$)/, ' i ')}${smer ? ', směr ' + smer : ''}.` }; } // směr jen když je v mapě jediný
    if (!q.d) return null; const po = (a, b) => a.v + bezL(a.z) - b.v - bezL(b.z), R = K.filter((k) => k.z.d === q.d).sort(po), R2 = R.length ? R : K.filter((k) => kolej(k.z.d, q.d)).sort(po); if (!R2.length) return null; const z = R2[0].z, co = { vlak: 'nejbližší vlakovou stanici', metro: 'nejbližší stanici metra', tram: 'nejbližší zastávku tramvaje', bus: 'nejbližší zastávku autobusu', taxi: 'nejbližší stanoviště taxi', lod: 'nejbližší přístaviště' }[z.d];
    if (q.l.length) return { z, asi: 1, pozn: `${q.l.length > 1 ? 'Linky' : 'Linku'} ${seznamL(q.l)} u žádné zastávky v mapě nemám. Ukazuju ${co}, je to jen přibližné.` }; const vic = R2.length > 1 && z.d !== 'taxi'; return { z, asi: vic && ['bus', 'tram'].includes(z.d) ? 1 : 0, pozn: !vic ? '' : ['bus', 'tram'].includes(z.d) ? `Která zastávka je ta pravá, mapa neví. Ukazuju ${co}, správné stanoviště najdeš na cedulích.` : `Je jich tu víc. Ukazuju ${co}, jinou vybereš klepnutím na mapě.` };
  }
  // nejbližší zastávka toho druhu; zastávka bez linek (často jen kyvadlo mezi terminály) dostane 150 m přirážku
  const bezL = (z) => (z.l.length || z.d === 'taxi' ? 0 : 150), nejbl = (O, F, d) => O.za.filter((z) => z.d === d).map((z) => [Math.min(dal(F, z), 9e4) + bezL(z), z]).sort((a, b) => a[0] - b[0]).map((q) => q[1])[0] || null;
  const umi = (O, tx) => { const q = pozadavek(tx); return !!q && (q.d ? O.za.some((z) => kolej(z.d, q.d)) : !!vyber(O, { g: [] }, q)); };

  // Pokyny pro chůzi venku: zatáčky, schody, přechody a na konci, na které straně zastávka je. s0 = kolik metrů cesty je už před tímhle kusem.
  function pokyny(T, z, o = {}) {
    const rdp = Pudorys.rdp, P = T.P, s = T.s, Q = rdp(P.map((p, i) => [p[0], p[1], i]), 4.5), uh = (a, b) => Math.atan2(b[0] - a[0], b[1] - a[1]), E = []; for (let i = 1; i < Q.length - 1; i++) { let a = uh(Q[i], Q[i + 1]) - uh(Q[i - 1], Q[i]); a = ((a + 3 * Math.PI) % (2 * Math.PI)) - Math.PI; E.push({ t: 'z', s: s[Q[i][2]], a: a * 180 / Math.PI }); }
    const Z = []; for (const e of E) { const m = Z[Z.length - 1]; if (m && e.s - m.s < 13) { m.a += e.a; if (m.a > 180) m.a -= 360; if (m.a < -180) m.a += 360; } else Z.push(e); } let V = Z.filter((e) => Math.abs(e.a) > 33 && e.s > 3 && T.L - e.s > 4);
    for (let i = 0; i < (T.t || []).length; i++) { const k = T.t[i] & 7, p = i ? T.t[i - 1] & 7 : -1; if (k !== p && (k === 1 || k === 2 || k === 3) && s[i + 1] - s[i] > .5) { let j = i; while (j + 1 < T.t.length && (T.t[j + 1] & 7) === k) j++; if (k !== 3 || s[j + 1] - s[i] > 25) V.push({ t: k === 1 ? 'p' : k === 2 ? 'r' : 'l', s: s[i], k: s[j + 1] }); } }
    V = V.filter((e) => e.t !== 'z' || !V.some((q) => q.t !== 'z' && e.s > q.s - 5 && e.s < q.k + 3)).sort((a, b) => a.s - b.s); const m = (d) => d < 15 ? 'pár kroků' : `${Math.round(d / 10) * 10}\u00a0m`, K = [{ t: 'o', s: 0 }, ...V], R = [], k = P[P.length - 1], p = P[Math.max(0, P.length - 2)], odst = Math.hypot(z.x - k[0], z.y - k[1]), kr = (k[0] - p[0]) * (z.y - k[1]) - (k[1] - p[1]) * (z.x - k[0]), strana = odst < 4 || P.length < 2 ? '' : Math.abs(kr) / (Math.hypot(k[0] - p[0], k[1] - p[1]) || 1) < odst * .5 ? 'před tebou' : kr > 0 ? 'vlevo' : 'vpravo';
    const cil = { vlak: 'Vchod na vlak', metro: 'Vchod do metra', taxi: 'Stanoviště taxi', lod: 'Přístaviště' }[z.d] || jmeno(z).replace(/, stanoviště.*$/, '') + (z.ns ? `, stanoviště ${z.ns},` : '');
    K.forEach((e, n) => { const x = K[n + 1], s1 = x ? x.s : T.L, d = s1 - (e.k || e.s); let a = '', i = 'rovne'; if (e.t === 'o') a = o.start || ''; else if (e.t === 'z') { a = Math.abs(e.a) > 150 ? 'Otoč se' : `Zahni ${e.a < 0 ? 'doleva' : 'doprava'}`; i = e.a < 0 ? 'vlevo' : 'vpravo'; } else if (e.t === 'p') { a = 'Jdi po schodech'; i = 'schody'; } else if (e.t === 'r') a = 'Přejdi silnici po přechodu'; else a = `Dalších ${m(e.k - e.s).replace('pár kroků', 'pár metrů')} jdi opatrně po kraji silnice, chodník tu v mapě není`;
      const jd = d < 8 ? '' : `jdi rovně ${m(d)}`, konec = x ? '' : strana ? `${cil} bude ${strana}.` : 'Jsi na místě.', tx = a && jd ? `${a}${e.t === 'l' ? '. Pak' : ' a'} ${jd}` : a || (jd ? jd[0].toUpperCase() + jd.slice(1) : ''); if (!tx && !konec) return; R.push({ i: tx ? i : 'cil', tx: [tx ? tx + '.' : '', konec].filter(Boolean).join(' '), s0: (o.s0 || 0) + e.s, s1: (o.s0 || 0) + s1 }); });
    return R.length ? R : [{ i: 'cil', tx: 'Jsi na místě.', s0: o.s0 || 0, s1: (o.s0 || 0) + T.L }];
  }
  // nejbližší bod na obrysu terminálu, když v mapě není žádný východ
  const naObrys = (O, x, y, kod) => { let b = null, bd = 1e9; for (const t of O.te) { if (kod && t.k !== kod) continue; for (let i = 0, n = t.q.length; i < n; i += 2) { const ax = t.q[i], ay = t.q[i + 1], bx = t.q[(i + 2) % n], by = t.q[(i + 3) % n], L = (bx - ax) ** 2 + (by - ay) ** 2, u = L ? Math.max(0, Math.min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / L)) : 0, px = ax + (bx - ax) * u, py = ay + (by - ay) * u, d = Math.hypot(px - x, py - y); if (d < bd) { bd = d; b = [px, py]; } } } return b; };
  const blizko = (O, x, y, r) => { const R = []; for (let i = 0; i < O.X.length; i++) { const d = Math.hypot(O.X[i] - x, O.Y[i] - y); if (d < r) R.push([i, d]); } return R; };
  return { nacti, mam: (i) => D[i] || null, pole, trasa, dal, pozadavek, vyber, nejbl, umi, pokyny, delky, jmeno, kratce, seznamL, naObrys, blizko, JM, NA, POR };
})();
