// Rychlá kontrola: skripty jdou načíst, JSON je platný a mapy terminálů sedí s údaji o letištích.
import { readFile, readdir } from 'node:fs/promises';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const A = fileURLToPath(new URL('../app/', import.meta.url)); let chyb = 0; const bez = new Set(); const zle = (x) => { chyb++; console.error('CHYBA', x); };
for (const f of await readdir(A)) { if (f.endsWith('.js')) { try { execFileSync(process.execPath, ['--check', A + f], { stdio: 'pipe' }); } catch (e) { zle(f + ': ' + String(e.stderr).split('\n').slice(0, 4).join(' ')); } } if (f.endsWith('.json')) JSON.parse(await readFile(A + f, 'utf8')); }
const D = JSON.parse(await readFile(A + 'databaze.json', 'utf8')), SEZ = /SEZ = \[(.*?)\]/.exec(await readFile(A + 'pudorys.js', 'utf8'))[1].match(/[A-Z]{3}/g);
for (const i of SEZ) { const P = JSON.parse(await readFile(`${A}pudorys/${i}.json`, 'utf8')), m = D.mapy[i]; if (!m) { zle(`${i}: v databaze.json chybí mapy.${i}`); continue; } const skup = new Set(P.ga.flatMap((g) => g[4].split(','))); for (const t of m.trasy) for (const z of [...t.t, ...t.v]) { const o = m.oblasti[z]; if (!o) zle(`${i}: oblast ${z} neexistuje`); else if (o[1] === 'gaty' ? !skup.has(z) && !P.body[z] : !P.body[z] && !['zona', 'prejezd'].includes(o[1])) bez.add(`${i} ${z}`); } console.log(i, P.ga.length, 'gatů,', P.mista.length, 'míst'); }
if (bez.size) console.log('Bez přesného místa v mapě (navigace je přeskočí nebo ukáže jen část):', [...bez].join(', '));
console.log(chyb ? `Nalezeno chyb: ${chyb}` : 'V pořádku'); process.exit(chyb ? 1 : 0);
