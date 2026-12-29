// Most mezi webovou částí a telefonem. Načítá se jen v aplikaci pro iPhone, před ostatními skripty.
(() => {
  window.NATIV = 1;
  const M = window.webkit.messageHandlers, ptej = (akce, x) => M.dotaz.postMessage(JSON.stringify({ akce, ...x })), $ = (i) => document.getElementById(i);
  // Claude přes vlastní API klíč uživatele. Bez klíče se aplikace chová, jako by hledání nebylo povolené.
  window.claude = { use: async (co) => co !== 'sample' ? null : { limits: async () => ({ webSearch: (await ptej('maklic')) === 'ano' }), json: async (text) => { const o = await ptej('claude', { text }), a = o.indexOf('{'), b = o.lastIndexOf('}'); if (a < 0) throw { code: 'spatna_odpoved' }; return JSON.parse(o.slice(a, b + 1)); } } };

  const D = Math.PI / 180, km = (a, b) => 12742 * Math.asin(Math.sqrt(Math.sin((b.lat - a.lat) * D / 2) ** 2 + Math.cos(a.lat * D) * Math.cos(b.lat * D) * Math.sin((b.lon - a.lon) * D / 2) ** 2));
  window.NATIV_KAL = async (od, kon) => { const o = await ptej('kalendar', { od, do: kon }); if (o === 'zakaz') throw { code: 'kalendar' }; return o; };
  let posl = '', ptam = false, kdy = 0;
  const posli = () => {
    const J = window.MujLet, ted = Date.now(), aktivni = J.let(), vse = J.lety().filter((n) => n.od && n.kam && n.arr > ted - 36e5);
    const x = JSON.stringify(vse.map((n) => ({ id: [n.od.iata, n.kam.iata, new Date(n.depP || n.dep).toISOString().slice(0, 10), n.cislo || n.znak || ''].join('-'), cislo: n.cislo ? J.hezky(n.cislo) : n.znak || n.od.iata + '–' + n.kam.iata, spol: n.dop || '', od: n.od.iata, odMesto: n.od.mesto, kam: n.kam.iata, kamMesto: n.kam.mesto, dep: n.dep, arr: n.arr, depT: J.hod(n.dep, n.od.tz), arrT: J.hod(n.arr, n.kam.tz), gate: n.g1 || '', terminal: n.t1 || '', gateKam: n.g2 || '', zpozdeni: n.zpoz || 0, zruseno: !!n.zrus, vyraz: J.priprava(n).vyraz, prijezd: J.hod(J.priprava(n).prijezd, n.od.tz), aktivni: n.dep === aktivni.dep && n.kam.iata === aktivni.kam.iata })));
    if (x !== posl) { posl = x; M.lety.postMessage(x); }
  };
  // Skutečná poloha letadla z otevřené sítě adsb.lol, bez klíče a bez Claude.
  const poloha = async () => {
    const J = window.MujLet, L = J && J.let(), ted = Date.now(); if (!L || L.ukazka || !L.znak || ptam || document.hidden || ted < L.dep - 18e5 || ted > L.arr + 72e5 || ted - kdy < 55e3) return;
    ptam = true; kdy = ted;
    try {
      const o = JSON.parse(await ptej('poloha', { znak: L.znak })); if (J.let() !== L || o.lat == null) return;
      const cela = km(L.od, L.kam), zb = km(o, L.kam), ule = km(L.od, o); if (ule + zb > cela * 1.35 + 250) return; // jiný let se stejným znakem
      if (o.zem) { if (ule < 9 && ted > L.dep + 6e5) { const p = ted + 9e5 - L.dep; J.cas(L.dep + p, L.arr + p); } return; }
      if (!(o.kmh > 150)) return;
      const arr = ted + zb / Math.max(o.kmh, 380) * 36e5 + (zb > 60 ? 12 : 6) * 6e4, dep = ted < L.dep ? ted - ule / Math.max(o.kmh, 380) * 36e5 - 12 * 6e4 : L.dep;
      if (Math.abs(arr - L.arr) > 18e4 && Math.abs(arr - L.arr) < 18e6 || dep !== L.dep) J.cas(dep, Math.round(arr / 6e4) * 6e4);
    } catch {} finally { ptam = false; }
  };

  document.addEventListener('DOMContentLoaded', () => {
    document.querySelector('meta[name=viewport]').content = 'width=device-width,initial-scale=1,maximum-scale=1,viewport-fit=cover';
    const s = document.createElement('style'); s.textContent = `:root{--h:max(16px,env(safe-area-inset-top));--d:max(16px,env(safe-area-inset-bottom))}body{-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}input{-webkit-user-select:text;user-select:text}
#tel{max-width:none;max-height:none;padding-top:var(--h);padding-bottom:var(--d)}#okno{padding-top:calc(var(--h) + 4px)!important;padding-bottom:calc(var(--d) + 16px)!important}.vrch>.hv{padding-top:calc(var(--h) + 4px)}
#dira{top:calc(200px + var(--h));width:min(74%,calc((100dvh - 200px - var(--h) - var(--karta,300px)) * .94))}`; document.body.append(s);
    const n = document.createElement('div'); n.innerHTML = '<h2>iPhone</h2><button type="button" class="hl2 ved">Upozornění, zamknutá obrazovka a klíč</button><div class="s">Uložené lety máš v telefonu celé a fungují bez internetu.</div>'; n.querySelector('button').onclick = () => M.nastaveni.postMessage('');
    const a = $('auto'); a.closest('div').after(n); a.closest('div').querySelector('.s').textContent = 'Během letu bere aplikace skutečnou polohu letadla z adsb.lol. Zpoždění před odletem, gate a teplotu ověřuje Claude, když v nastavení telefonu vložíš vlastní klíč k API.';
    for (const e of document.querySelectorAll('#plan .s')) if (e.textContent.includes('čerpá tvůj limit')) e.textContent = e.textContent.replace('čerpá tvůj limit', 'platí se přes tvůj klíč k API');
    addEventListener('mujlet', () => { posli(); poloha(); }); setInterval(poloha, 60e3); document.addEventListener('visibilitychange', () => { if (!document.hidden) { posli(); poloha(); } });
    document.addEventListener('click', (e) => { const o = e.target.closest && e.target.closest('a[href^="http"]'); if (o) { e.preventDefault(); M.odkaz.postMessage(o.href); } }, true);
  });
})();
