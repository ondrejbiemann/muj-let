// Odletové a příletové tabule letišť v jednom tvaru: gate, terminál, přepážky, pás se zavazadly, zpoždění.
// Běží jako Cloudflare Worker (export default) a stejnou funkci používá místní server (import { odpoved }).
// Adresa: /tabule?letiste=PRG&smer=o&druhe=VIE&cas=1798600000000   (smer o = odlety, p = přílety, druhe = cíl nebo místo odletu, cas = plánovaný čas letu v ms)
// Zdroj jsou veřejné tabule na webech letišť. Nejsou to oficiální rozhraní, mohou se změnit. Každé letiště se čte nejvýš jednou za 90 s.
const UA = 'Mozilla/5.0 (compatible; flight-board/1.0)', PAMET = new Map(), DRZ = 90000;
// číslo letu bez mezer a úvodních nul: "BA0859" -> "BA859", "OS 239" -> "OS239", "EZY2662" zůstane
export const cis = (s) => { const t = String(s || '').toUpperCase().replace(/[^A-Z0-9]/g, ''), m = /^([A-Z]{3}|[A-Z0-9]{2})0*(\d{1,4})([A-Z]?)$/.exec(t); return m ? m[1] + m[2] + m[3] : t; };
const term = (t) => String(t || '').replace(/^T(?=\d)/i, '').slice(0, 6), dve = (n) => String(n).padStart(2, '0');
const stahni = async (u) => { const r = await fetch(u, { headers: { 'user-agent': UA, accept: 'application/json' } }); if (!r.ok) throw Error('zdroj ' + r.status); return r.json(); };

const ZDROJE = {
  PRG: { jmeno: 'Letiště Praha', web: 'https://www.prg.aero/prehled-letu',
    async nacti(smer, cas) { const d = new Date(cas - 3 * 36e5 + 36e5), od = `${dve(d.getUTCDate())}-${dve(d.getUTCMonth() + 1)}-${d.getUTCFullYear()}_${dve(d.getUTCHours())}-00`; // čas v adrese je pražský, hodina navíc stačí na zimu i léto
      const L = await stahni(`https://api.prg.aero/${smer === 'o' ? 'departures' : 'arrivals'}-shorttime?offset=0&limit=150&from=${od}`);
      return L.map((f) => { const g = String(f.gates || '').trim().toUpperCase(), st = String(f.state || '').trim(); return { c: [cis(f.flyNumber), ...(f.codeshare || []).map((x) => cis(x.flyNumber))], a: f['company-id'] || '', k: f['destination-id'] || '', p: Date.parse(f.time) || 0, n: f['time-new'] ? Date.parse(f['time-new']) || null : null, t: term(f.terminal), g: /^[A-Z]\d{1,2}[A-Z]?$/.test(g) ? g : '', o: /^[A-Z]$/.test(g) ? g : g.slice(0, 1).replace(/[^A-Z]/, ''), ch: smer === 'o' && f.chin_counters ? String(f.chin_counters) : '', pas: smer === 'p' && f.pas ? String(f.pas) : '', s: st === '-' ? '' : st, zr: /zrušen/i.test(st) }; }); } },
  VIE: { jmeno: 'Letiště Vídeň', web: 'https://www.viennaairport.com/passagiere/ankunft__abflug/abfluege',
    async nacti(smer) { const d = await stahni(`https://www.viennaairport.com/jart/prj3/va/data/flights/${smer === 'o' ? 'out' : 'inc'}.json`), L = d.monitor && (d.monitor.departure || d.monitor.arrival) || [];
      const ST = { AIR: 'Odletělo', CLS: 'Nástup ukončen', BRD: 'Nástup', GCL: 'Gate zavřený', GOP: 'Gate otevřený', DEL: 'Zpoždění', CNL: 'Zrušeno', CXL: 'Zrušeno', LDG: 'Přistálo', APP: 'Na přiblížení', BLI: 'Na stání', EST: 'Očekávaný přílet' };
      return L.map((f) => { const m = (f.destinations || f.origins || [])[0] || {}, k = f.status && f.status.code || ''; return { c: [cis(f.fn), ...(f.codeshares || []).map((x) => cis(typeof x === 'string' ? x : x && x.fn))].filter(Boolean), a: f.airline && f.airline.icaoCode || '', k: m.iataCode || '', p: Date.parse(f.scheduledatetime) || 0, n: f.actualdatetime ? Date.parse(f.actualdatetime) || null : null, t: term(f.checkin && f.checkin.terminal), g: String(f.gate || '').toUpperCase(), o: String(f.gateArea || '').toUpperCase(), ch: f.checkin && f.checkin.range ? String(f.checkin.range) : '', pas: f.belt && f.belt.belt ? String(f.belt.belt) : '', s: ST[k] || '', zr: k === 'CNL' || k === 'CXL' }; }); } },
};
export const LETISTE = Object.keys(ZDROJE);

// lety jednoho letiště a směru kolem daného času, jen ty z nebo do letiště "druhe"
export async function tabule(letiste, smer, druhe, cas) {
  const Z = ZDROJE[letiste]; if (!Z || !/^[op]$/.test(smer) || !/^[A-Z]{3}$/.test(druhe) || !(cas > 0)) throw Object.assign(Error('dotaz'), { kod: 400 });
  const kl = letiste + smer + (letiste === 'PRG' ? Math.floor(cas / 36e5) : ''), ted = Date.now(); let z = PAMET.get(kl);
  if (!z || ted - z.t > DRZ) { z = { t: ted, d: Z.nacti(smer, cas) }; z.d.catch(() => PAMET.delete(kl)); PAMET.set(kl, z); if (PAMET.size > 200) for (const [k, v] of PAMET) if (ted - v.t > DRZ) PAMET.delete(k); }
  const L = await z.d; return { letiste, smer, zdroj: Z.jmeno, web: Z.web, cas: z.t, lety: L.filter((f) => f.k === druhe && Math.abs(f.p - cas) < 12 * 36e5) };
}
export async function odpoved(adresa) {
  const u = new URL(adresa), H = { 'content-type': 'application/json; charset=utf-8', 'access-control-allow-origin': '*', 'cache-control': 'public, max-age=60' };
  if (u.pathname !== '/tabule') return new Response('{"chyba":"neznámé"}', { status: 404, headers: H });
  try { return new Response(JSON.stringify(await tabule(String(u.searchParams.get('letiste') || '').toUpperCase(), u.searchParams.get('smer') || '', String(u.searchParams.get('druhe') || '').toUpperCase(), +u.searchParams.get('cas'))), { headers: H }); }
  catch (e) { return new Response(JSON.stringify({ chyba: e.kod === 400 ? 'dotaz' : 'zdroj' }), { status: e.kod || 502, headers: H }); }
}
export default { fetch: (q) => q.method === 'GET' ? odpoved(q.url) : new Response('', { status: 405 }) };
