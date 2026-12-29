# z cesta.js vytáhne ověřené údaje do databaze.json (zároveň podklad pro živou databázi) a přepíše kód na čtení z databáze
import re,subprocess,json
p='/home/claude/let/app/cesta.js';s=open(p).read()
i=s.index("  // Uzávěrky společností v minutách");j=s.index("  const NAZ = {")
blok=s[i:j]
js=blok+"""
const Z=(a)=>a.map(([nazev,url])=>[nazev,url]);const O={letiste:{},spolecnost:{}};
for(const k in INFO){const x=INFO[k],c=(y)=>{const {zdroje,...r}=y;return r};O.letiste[k]={overeno:'2026-12-28',predstih:x.predstih,doprava:x.doprava,doprava_poznamka:x.dopP,S:c(x.S),N:c(x.N),prilet:k==='PRG'?{prestup:'Mezi terminály projdeš vnitřkem asi za 5 až 10 minut. Při přestupu mezi lety v Schengenu a mimo něj tě čeká pasová i bezpečnostní kontrola.'}:{prestup:'Mezi gaty C/D a F/G jezdí zdarma autobus od 5:30 do 23:30, asi 4 minuty. Na části přestupů je nová bezpečnostní kontrola.'},tipy:[],zdroje:Z(x.S.zdroje)}}
const N={FR:'Ryanair',W6:'Wizz Air',QS:'Smartwings',OK:'Czech Airlines',KL:'KLM'};for(const k in N){const x=SP[k];O.spolecnost[k]={overeno:'2026-12-28',nazev:N[k],kufr:x.kufr,kufr_dal:x.dal||0,gate:x.gate||0,jinak:x.jinak||{},online:x.on||'',zdroje:[x.z]}}
console.log(JSON.stringify(O));"""
open('/home/claude/db/v.js','w').write(js);O=json.loads(subprocess.check_output(['node','/home/claude/db/v.js']))
json.dump(O,open('/home/claude/let/app/databaze.json','w'),ensure_ascii=False,separators=(',',':'));print({k:list(v) for k,v in O.items()})
s=s[:i]+r'''  // Databáze: otevřená data pro všechna letiště (zaklad.json), poslední známý stav ověřených údajů (databaze.json) a nad tím živá databáze na internetu.
  const DB = { z: null, d: null, ziva: null, ceka: new Map() }, ALIAS = { W4: 'W6', W9: 'W6', '5W': 'W6' }, soubor = (u) => fetch(u).then((r) => r.ok ? r.json() : null).catch(() => null);
  const dok = (kol, id) => { id = kol === 'spolecnost' ? ALIAS[id] || id : id; if (!id) return null; const a = pam(`mujlet.db.${kol}.${id}`, null), b = DB.d && DB.d[kol] && DB.d[kol][id]; return a && a.d && (!b || String(a.d.overeno) >= String(b.overeno)) ? a.d : b || null; };
  const zive = (kol, id) => { id = kol === 'spolecnost' ? ALIAS[id] || id : id; const k = `${kol}/${id}`, a = pam(`mujlet.db.${kol}.${id}`, null); if (!id || !/^[A-Z0-9]{2,4}$/.test(id) || (a && Date.now() - a.kdy < 6 * H)) return Promise.resolve(false); if (DB.ceka.has(k)) return DB.ceka.get(k);
    const p = (async () => { const db = await (DB.ziva ||= window.claude && window.claude.use ? window.claude.use('db') : Promise.resolve(null)); if (!db) { DB.ziva = null; return false; } const s = await db.doc(k).get(); if (s.exists) { zapis(`mujlet.db.${kol}.${id}`, { kdy: Date.now(), d: s.data() }); return true; } if (!s.metadata || !s.metadata.fromCache) { zapis(`mujlet.db.${kol}.${id}`, { kdy: Date.now(), d: null }); if (!dok(kol, id)) await db.doc(`prani/${kol}-${id}`).set({ kol, id, kdy: Date.now() }).catch(() => {}); } return false; })().catch(() => false).finally(() => DB.ceka.delete(k)); DB.ceka.set(k, p); return p; };
  const priprav = async (L) => { if (!DB.z) [DB.z, DB.d] = await Promise.all([soubor('zaklad.json'), soubor('databaze.json')]); if (L.ukazka) return; const R = await Promise.all([zive('letiste', L.od.iata), zive('letiste', L.kam.iata), zive('spolecnost', L.kod)]); return R.some(Boolean); };
  const zakl = (a) => DB.z && DB.z.letiste[a.iata] || [null, '', ''], stat = (a) => DB.z && DB.z.zeme[zem(a)] || ['', ''], datC = (d) => { const m = /^(\d{4})-(\d\d)-(\d\d)/.exec(d || ''); return m ? `${+m[3]}. ${+m[2]}. ${m[1]}` : ''; };
  const vstup = (a) => { const v = stat(a)[1], n = parseInt(v); return n > 0 ? `S českým pasem můžeš bez víza až na ${n} dní.` : { 'visa free': 'S českým pasem můžeš bez víza.', 'visa on arrival': 'Vízum se vyřizuje po příletu.', 'e-visa': 'Předem si vyřiď elektronické vízum.', eta: 'Předem si vyřiď elektronické povolení k cestě.', 'visa required': 'Potřebuješ předem vyřízené vízum.' }[v] || ''; };
'''+s[j:]
def z(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]);s=s.replace(a,b)
z("I = INFO[L.od.iata], W = zWebu(L, 0)","I = dok('letiste', L.od.iata), W = zWebu(L, 0)")
z("s = SP[L.kod] || {}","s = dok('spolecnost', L.kod) || {}")
z("Math.max(60, s.dal || 0)","Math.max(60, s.kufr_dal || 0)")
z("t: [s.on || 'Online","t: [s.online || 'Online")
z(": 'Zkontroluj platnost pasu a jestli nepotřebuješ vízum.';",": (vstup(gu) ? vstup(gu) + ' ' : '') + 'Zkontroluj platnost pasu a podmínky vstupu si před cestou ověř.', pasI = !(EU.has(z) || !z || ['GB', 'US', 'CA'].includes(z)) && vstup(gu);")
z("zdroje: [...(s.z ? [s.z] : []), ...(X.zdroje || [])]","zdroje: [...(s.zdroje || []), ...(w.zdroje || []), ...(I && I.zdroje || []), ...(pasI ? [['Passport Index, vízová pravidla', 'https://github.com/ilyankou/passport-index-dataset']] : [])]")
z("dopP: I ? I.dopP : ''","dopP: I && I.doprava_poznamka || ''",2)
z("I ? I.doprava : []","I && I.doprava || []",2)
z("tipy: w.tipy || []","tipy: w.tipy && w.tipy.length ? w.tipy : I && I.tipy || []",2)
z("I = INFO[L.kam.iata], W = zWebu(L, 1), w = W ? W.o : {}","I = dok('letiste', L.kam.iata), W = zWebu(L, 1), w = { ...(I && I.prilet || {}), ...Object.fromEntries(Object.entries(W ? W.o : {}).filter(([, x]) => x && (!Array.isArray(x) || x.length))) }")
z("X = SP[P2.kod] || {}","X = dok('spolecnost', P2.kod) || {}")
z("w.prestup || (L.kam.iata === 'VIE' ? 'Mezi gaty C/D a F/G jezdí zdarma autobus, asi 4 minuty. Na části přestupů je nová bezpečnostní kontrola.' : 'Na některých letištích tě čeká nová bezpečnostní kontrola.')","w.prestup || 'Na některých letištích tě čeká nová bezpečnostní kontrola.'")
z("else R.push({ id: 'mesto', do: 0, t: [w.mesto || (L.kam.iata === 'PRG' ? `Z Terminálu ${N ? 1 : 2} vyjdi před halu, zastávky jsou hned venku.` : 'Vyjdi do příletové haly, dopravu do města tam ukazují cedule.')], dop: 1 });","else { const v = zakl(L.kam)[0], m = stat(L.kam)[0]; R.push({ id: 'mesto', do: 0, t: [w.mesto || 'Vyjdi do příletové haly, dopravu do města tam ukazují cedule.', v ? `Do centra je to ${v < 10 ? String(v).replace('.', ',') : Math.round(v)} km, autem asi ${min(Math.ceil((v * 1.35 / (v > 40 ? 75 : 42) * 60 + 8) / 5) * 5)}.` : '', m && zem(L.kam) !== 'CZ' ? `Měna: ${m}.` : ''], dop: 1 }); }")
z("zdroje: [...(w.zdroje || []), ...(I ? I[N ? 'N' : 'S'].zdroje : [])]","zdroje: [...(W && W.o.zdroje || []), ...(I && I.zdroje || [])]")
z("S.W ? 'Doplněno z webu ' + new Date(S.W.kdy).toLocaleDateString('cs-CZ') + '.' : S.I ? `Údaje o letišti ověřené ${S.I.over}. Časy front jsou odhad.` : 'Zatím obecný postup. Časy front jsou odhad.'","S.W ? 'Doplněno přes Claude ' + new Date(S.W.kdy).toLocaleDateString('cs-CZ') + '.' : S.I ? `Údaje z databáze, ověřené ${datC(S.I.overeno)}. Časy front jsou odhad.` : `Podrobnosti o letišti ${a.mesto} v databázi ještě nejsou. Letiště je zapsané do fronty a doplní se samo. Zatím vidíš obecný postup, časy front jsou odhad.`")
z("K.zdroje(z, S.zdroje.map","const wb = zakl(a)[1]; K.zdroje(z, [...S.zdroje, ...(wb ? [['web letiště ' + a.mesto, wb]] : [])].map")
z("bezi ? 'Hledám na webu' : S.W ? 'Ověřit znovu' : S.I ? 'Doplnit podle mého letu' : 'Zjistit, jak to chodí na tomhle letišti'","bezi ? 'Hledám na webu' : S.W ? 'Ověřit znovu přes Claude' : S.I ? 'Upřesnit pro můj let přes Claude' : 'Nechci čekat, zjistit přes Claude'")
z("el('button', 'hl2' + (S.I || S.W ? ' ved' : ''),","el('button', 'hl2 ved',")
z("'Claude dohledá terminál, kontroly, uzávěrky a dopravu. Trvá to asi minutu a čerpá tvůj limit.'","'Nepovinné. Trvá to asi minutu a čerpá tvůj limit.'")
z("'Claude dohledá terminál, kontroly, uzávěrky a dopravu. Platí se přes tvůj klíč k API.'","'Nepovinné, platí se přes tvůj klíč k API.'")
z("return { kresli: (i) => { otev = null; zprava = ''; kresli(i); },","return { priprav: (L) => priprav(L).then((n) => { if (n && K.L() === L && !V.hidden && V.offsetParent && !bezi) kresli(); return n; }), kresli: (i) => { otev = null; zprava = ''; kresli(i); if (!DB.z) priprav(K.L()).then(() => { if (!V.hidden) kresli(); }); },")
open(p,'w').write(s)
p='/home/claude/let/app/pruvodce.js';s=open(p).read();z("casy: kroky.casy, ve: kroky.ve,","casy: kroky.casy, ve: kroky.ve, priprav: kroky.priprav,");open(p,'w').write(s)
p='/home/claude/let/app/app.js';s=open(p).read()
z("hlavicka(); $('stit').textContent = 'Stavím krajinu';","hlavicka(); pru.priprav(n).then(() => { if (L === n) hlavicka(); }); $('stit').textContent = 'Stavím krajinu';")
z("if (x && y) { od = Data.ven(x); kam = Data.ven(y); }","if (x && y) { od = Data.ven(x); kam = Data.ven(y); } else { const S_ = [...t.matchAll(/[A-ZÀ-Ž][a-zà-ž]{3,}(?: [A-ZÀ-Ž][a-zà-ž]{3,})?/g)].map((m) => { const w = Data.bez(m[0]), v = { vidne: 'viden', vidni: 'viden', rima: 'rim', rimu: 'rim', brna: 'brno', brne: 'brno' }[w] || w; return Data.LET.filter((a) => a.tras > 8 && a.b.length > 2 && Math.abs(a.b.length - v.length) < 4 && a.b.slice(0, Math.max(3, a.b.length - 1)) === v.slice(0, Math.max(3, a.b.length - 1)) && (a.b.length > 4 || v.startsWith(a.b.slice(0, -1)))).sort((a, b) => b.tras - a.tras)[0]; }).filter(Boolean), q = S_.find((a) => a.mesto !== S_[0].mesto); if (S_[0] && q) { od = Data.ven(S_[0]); kam = Data.ven(q); } }")
open(p,'w').write(s)
