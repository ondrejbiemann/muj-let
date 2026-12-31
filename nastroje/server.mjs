// Místní server: ukáže složku app/ v prohlížeči a nahradí to, co jinak dělá prostředí Claude
// (hledání na webu přes vlastní API klíč, databáze jako soubor data/mistni-db.json). Bez závislostí.
import { createServer } from 'node:http';
import { readFile, writeFile, stat } from 'node:fs/promises';
import { existsSync, readFileSync } from 'node:fs';
import { extname, join, normalize, sep } from 'node:path';
import { networkInterfaces } from 'node:os';
import { fileURLToPath } from 'node:url';
import { odpoved } from '../server/tabule.js';

const KOREN = fileURLToPath(new URL('..', import.meta.url)), APP = join(KOREN, 'app'), DB = join(KOREN, 'data', 'mistni-db.json');
if (existsSync(join(KOREN, '.env'))) for (const r of readFileSync(join(KOREN, '.env'), 'utf8').split(/\r?\n/)) { const m = /^\s*([A-Z_]+)\s*=\s*(.*?)\s*$/.exec(r); if (m && m[2] && !process.env[m[1]]) process.env[m[1]] = m[2]; }
const PORT = +process.env.PORT || 5173, KLIC = process.env.ANTHROPIC_API_KEY || '', MODEL = process.env.CLAUDE_MODEL || 'claude-sonnet-5-6', SIT = process.argv.includes('--sit');
const TYPY = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8', '.webp': 'image/webp', '.png': 'image/png', '.svg': 'image/svg+xml', '.css': 'text/css; charset=utf-8', '.woff2': 'font/woff2', '.webmanifest': 'application/manifest+json; charset=utf-8' };

const telo = (q) => new Promise((ok, ne) => { let s = ''; q.on('data', (c) => { s += c; if (s.length > 2e6) { ne(Error('velké')); q.destroy(); } }); q.on('end', () => { try { ok(JSON.parse(s || '{}')); } catch (e) { ne(e); } }); q.on('error', ne); });
const json = (o, x, k = 200) => { o.writeHead(k, { 'content-type': TYPY['.json'], 'cache-control': 'no-store' }); o.end(JSON.stringify(x)); };
let fronta = Promise.resolve(); const nactiDb = async () => { try { return JSON.parse(await readFile(DB, 'utf8')); } catch { return {}; } };

// Jeden dotaz na Claude s hledáním na webu. Dlouhé hledání se může přerušit (pause_turn), pak se pokračuje stejnou zprávou.
async function claude(text, web) {
  const zpravy = [{ role: 'user', content: text }]; let vse = [];
  for (let n = 0; n < 6; n++) {
    const r = await fetch('https://api.anthropic.com/v1/messages', { method: 'POST', headers: { 'content-type': 'application/json', 'x-api-key': KLIC, 'anthropic-version': '2023-06-01' }, body: JSON.stringify({ model: MODEL, max_tokens: 8000, messages: zpravy, ...(web ? { tools: [{ type: 'web_search_20250305', name: 'web_search', max_uses: 6 }] } : {}) }) });
    const d = await r.json(); if (!r.ok) throw Object.assign(Error(d.error?.message || 'chyba API'), { code: r.status === 429 ? 'rate_limited' : r.status === 401 ? 'neni' : 'chyba' });
    vse.push(...(d.content || [])); if (d.stop_reason !== 'pause_turn') break; zpravy.push({ role: 'assistant', content: d.content });
  }
  const od = vse.map((x) => x.type).lastIndexOf('web_search_tool_result') + 1; return vse.slice(od).filter((x) => x.type === 'text').map((x) => x.text).join('');
}

// Náhrada za window.claude. Kalendář Google tu není, appka to sama ohlásí.
const NAHRADA = `(() => { if (window.claude) return; const pos = (u, x) => fetch(u, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(x) }).then((r) => r.json());
const S = { limits: async () => ({ webSearch: ${!!KLIC} }), json: async (text, x = {}) => { const o = await pos('/__mistni/claude', { text, web: !!x.webSearch }); if (x.signal && x.signal.aborted) throw { code: 'cancelled' }; if (o.chyba) throw { code: o.chyba, message: o.zprava }; const a = o.text.indexOf('{'), b = o.text.lastIndexOf('}'); try { return JSON.parse(o.text.slice(a, b + 1)); } catch { throw { code: 'invalid_json', text: o.text }; } } };
const D = { doc: (cesta) => ({ get: async () => { const o = await pos('/__mistni/db', { akce: 'get', cesta }); return { exists: !!o.data, data: () => o.data, metadata: { fromCache: false } }; }, set: (data) => pos('/__mistni/db', { akce: 'set', cesta, data }), delete: () => pos('/__mistni/db', { akce: 'delete', cesta }) }) };
window.claude = { use: async (k) => k === 'sample' ? S : k === 'db' ? D : null }; })();`;

const mistni = new Set(['127.0.0.1', '::1', '::ffff:127.0.0.1']);
createServer(async (q, o) => {
  try {
    const u = new URL(q.url, 'http://x');
    if (u.pathname === '/tabule' || u.pathname === '/poloha' || u.pathname === '/kurzy') { const r = await odpoved('http://x' + q.url); o.writeHead(r.status, Object.fromEntries(r.headers)); return o.end(await r.text()); } // tabule letišť, stejný kód poběží na serveru
    if (u.pathname.startsWith('/__mistni/')) {
      if (u.pathname.endsWith('/claude.js')) { o.writeHead(200, { 'content-type': TYPY['.js'], 'cache-control': 'no-store' }); return o.end(NAHRADA); }
      // Dotazy stojí peníze a zapisují: jen POST s JSON ze stejné stránky. Z jiného zařízení jen s volbou --sit.
      if (q.method !== 'POST' || !/^application\/json/.test(q.headers['content-type'] || '') || (q.headers.origin && new URL(q.headers.origin).host !== q.headers.host) || (!SIT && !mistni.has(q.socket.remoteAddress))) return json(o, { chyba: 'zakazano' }, 403);
      const x = await telo(q);
      if (u.pathname.endsWith('/claude')) { if (!KLIC) return json(o, { chyba: 'neni' }); try { return json(o, { text: await claude(String(x.text || ''), x.web) }); } catch (e) { console.error('Claude:', e.message); return json(o, { chyba: e.code || 'chyba', zprava: e.message }); } }
      if (u.pathname.endsWith('/db')) { const c = String(x.cesta || ''); if (!/^[a-z]+\/[A-Za-z0-9-]+$/.test(c)) return json(o, { chyba: 'cesta' }, 400); return json(o, await (fronta = fronta.catch(() => {}).then(async () => { const d = await nactiDb(); if (x.akce === 'get') return { data: Object.hasOwn(d, c) ? d[c] : null }; if (x.akce === 'set') d[c] = x.data; else if (x.akce === 'delete') delete d[c]; else return { chyba: 'akce' }; await writeFile(DB, JSON.stringify(d, null, 1)); return { ok: 1 }; }))); }
      return json(o, { chyba: 'neznámé' }, 404);
    }
    let p = normalize(join(APP, decodeURIComponent(u.pathname))); if (p !== APP && !p.startsWith(APP + sep)) { o.writeHead(403); return o.end(); } const s = await stat(p).catch(() => null); if (s && s.isDirectory()) p = join(p, 'index.html');
    let d = await readFile(p); if (p.endsWith('index.html')) d = Buffer.from(d.toString('utf8').replace('<script src="svet3d.js">', '<script src="/__mistni/claude.js"></script>\n<script src="svet3d.js">'));
    o.writeHead(200, { 'content-type': TYPY[extname(p)] || 'application/octet-stream', 'cache-control': 'no-cache' }); o.end(d);
  } catch (e) { o.writeHead(e.code === 'ENOENT' ? 404 : 500); o.end(); }
}).listen(PORT, SIT ? '0.0.0.0' : '127.0.0.1', () => { console.log(`Můj let běží na http://localhost:${PORT}`); if (SIT) for (const a of Object.values(networkInterfaces()).flat()) if (a.family === 'IPv4' && !a.internal) console.log(`Z telefonu na stejné Wi-Fi: http://${a.address}:${PORT}`); console.log(KLIC ? `Hledání na webu zapnuté, model ${MODEL}.` : 'Hledání na webu vypnuté, chybí ANTHROPIC_API_KEY v souboru .env. Zbytek funguje.'); });
