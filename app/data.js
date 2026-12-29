// Letiště světa, skutečně odlétané lety (ADS-B, adsb.lol) a jejich hledání při psaní.
{
  const bez = (s) => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9 ]+/g, ' ').replace(/\s+/g, ' ').trim(), json = (u) => fetch(u).then((r) => { if (!r.ok) throw Error(u); return r.json(); }), NS = 40;
  const hash = (k) => [...k].reduce((t, c, i) => t + (i * 7 + 1) * c.charCodeAt(0), 0), pam = new Map(), soubor = (u) => { if (!pam.has(u)) { const p = json(u); p.catch(() => pam.delete(u)); pam.set(u, p); } return pam.get(u); };
  let LET = [], PO = new Map(), SPOL = {}, JM = {}, ZEM = null;
  const z = { LET, async nacti() {
    const [l, s, n] = await Promise.all([soubor('letiste.json'), soubor('spolecnosti.json'), soubor('jmenaspol.json')]); SPOL = s; JM = n;
    LET = l.letiste.map(([iata, mesto, lat, lon, tz, vyska, zeme, icao, tras], i) => ({ iata, mesto, lat, lon, tz: l.pasma[tz], vyska, zeme, icao, tras, b: bez(mesto) })); z.LET = LET; PO = new Map(LET.map((a) => [a.iata, a]));
    // mapa států a moří: jeden bod = 0,2 stupně
    try { const [j, o] = await Promise.all([json('jmena.json'), fetch('staty.webp').then((r) => r.blob()).then((b) => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }))]), c = document.createElement('canvas'); c.width = o.width; c.height = o.height; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(o, 0, 0); ZEM = { ...j, w: o.width, h: o.height, d: x.getImageData(0, 0, o.width, o.height).data }; } catch {} },
  zeme(p) { if (!ZEM) return ''; const x = Math.floor((p.lon + 540) % 360 / 360 * ZEM.w), y = Math.max(0, Math.min(ZEM.h - 1, Math.floor((90 - p.lat) / 180 * ZEM.h))), k = (y * ZEM.w + x) * 4; return ZEM.staty[ZEM.d[k]] || ZEM.more[ZEM.d[k + 1]] || 'moře'; },
  kod: (k) => { const a = PO.get(String(k).toUpperCase()); return a ? z.ven(a) : null; }, ven: (a) => ({ iata: a.iata, mesto: a.mesto, lat: a.lat, lon: a.lon, tz: a.tz }),
  // letiště podle textu: kód, celý název, začátek názvu (víc tras = dřív)
  letiste(t, vic) { const q = bez(t); if (!q) return vic ? [] : null; const K = PO.get(q.toUpperCase()); const R = LET.filter((a) => a.b === q || (q.length > 1 && (a.b.startsWith(q) || a.b.includes(' ' + q)))); R.sort((a, b) => (b.b === q) - (a.b === q) || b.b.startsWith(q) - a.b.startsWith(q) || b.tras - a.tras); if (K && q.length === 3) { const i = R.indexOf(K); if (i >= 0) R.splice(i, 1); R.unshift(K); } return vic ? R : R[0] || null; },
  mesta(a) { return LET.filter((x) => x.mesto === a.mesto && x.zeme === a.zeme && x.tras > 0).concat(a.tras ? [] : [a]); }, // Londýn = všechna londýnská letiště
  skutecne: async (k) => (await soubor(`real/${hash(k) % NS}.json`))[k] || null,
  // skutečný pohyb po zemi: kde let stával a ze které dráhy létal (adsb.lol)
  zem: async (k) => { try { return (await soubor(`zem/${hash(k) % NS}.json`))[k] || null; } catch (e) { return null; } }, icao: (kod) => Object.keys(SPOL).find((k) => SPOL[k][0] === kod) || '',
  lety: async (k) => ((await soubor(`lety/${hash(k) % NS}.json`).catch(() => ({})))[k] || [[], []])[0], trasy: async (k) => ((await soubor(`lety/${hash(k) % NS}.json`).catch(() => ({})))[k] || [[], []])[1],
  spol: (znak) => SPOL[String(znak).slice(0, 3)] || ['', ''], jmeno: (iata) => JM[iata] || Object.values(SPOL).find((x) => x[0] === iata)?.[1] || '', jeSpol: (iata) => Object.values(SPOL).some((x) => x[0] === iata),
  radek: (od, r) => { const [kam, znak, cislo, vz, blok, dny, typy, hl, gs, oat, to, ti, n] = r, [kod, dop] = z.spol(znak), h = []; for (let i = 0; i < hl.length; i += 2) h.push([hl[i], hl[i + 1]]); return { od, kam, znak, cislo, kod, dop, vz, blok: Math.abs(blok), dny, typ: typy.split('/')[0], hl: h, gs, oat, to: to ?? 14, ti: ti ?? 6, n }; },
  // lety mezi dvěma městy; stejné lety pod různými volacími znaky se spojí
  async mezi(od, kam) { const O = z.mesta(od), K = new Set(z.mesta(kam).map((a) => a.iata)), V = []; for (const a of O) for (const r of await z.lety(a.iata)) if (K.has(r[0])) V.push(z.radek(a.iata, r)); V.sort((a, b) => a.vz - b.vz); const o = []; for (const f of V) { const s = o.find((g) => g.od === f.od && g.kam === f.kam && g.kod === f.kod && Math.abs(g.vz - f.vz) < 25); if (!s) { o.push(f); continue; } s.dny |= f.dny; s.n += f.n; if (!s.cislo && f.cislo) Object.assign(s, { cislo: f.cislo, znak: f.znak }); } return o; },
  async podleCisla(t) { const m = /^([A-Z][A-Z0-9]|[0-9][A-Z]|[A-Z]{3})\s*(\d{1,4}[A-Z]{0,2})$/.exec(t.toUpperCase().trim()); if (!m) return null; const P = m[1].length === 3 ? [m[1]] : Object.keys(SPOL).filter((k) => SPOL[k][0] === m[1]), V = []; for (const p of P) { const c = (await soubor(`cisla/${hash(p) % 10}.json`).catch(() => ({})))[p]; if (!c) continue; const q = m[2]; for (const k in c) { const h = k.replace(/^0+/, ''); if (h.startsWith(q)) for (const x of new Set(c[k])) V.push([h === q ? 0 : 1, h.length, p + k, x.slice(0, 3), x.slice(3)]); } } V.sort((a, b) => a[0] - b[0] || a[1] - b[1]); const o = []; for (const [pr, , zn, a, b] of V.slice(0, 10)) { const r = (await z.lety(a)).find((x) => x[1] === zn && x[0] === b); if (r) o.push({ ...z.radek(a, r), presne: !pr }); } return o; },
  bez };
  window.Data = z;
}
