# Můj let

Osobní webová aplikace pro telefon: 3D let podle skutečných dat, průvodce letištěm (kdy přijet, kontroly, gate, přestup, cesta do města), mapa terminálu s navigací a hledání letů i s přestupem. Čisté HTML, CSS a JavaScript bez frameworku a bez sestavení, jen 3D motor se skládá přes esbuild.

## Jak mluvit s uživatelem
- Česky, tykej. Odpovědi krátké, nejdřív výsledek. Není programátor, nevysvětluj nástroje.
- Texty v aplikaci: česky, tykání, krátké věty, žádné pomlčky uvnitř vět, žádná technická slova.

## Spuštění
- `npm install`, `npm start` → http://localhost:5173. `npm start -- --sit` zpřístupní appku i telefonu na stejné Wi-Fi.
- Hledání na webu potřebuje `.env` s `ANTHROPIC_API_KEY` (vzor `.env.priklad`). Bez něj funguje vše ostatní.
- `npm run kontrola` po každé změně (syntaxe, JSON, mapy). `npm run motor` po změně ve složce `motor/`.
- Testy: `pip install playwright pillow`, `playwright install chromium`, pak `python testy/mapa.py prgC,addT`, `python testy/navigace.py addT`, `python testy/prestup.py`. Obrázky jsou v `testy/vystup/`, vždy se na ně podívej. Na Windows nastav `PYTHONUTF8=1` (terminál ve VS Code to má nastavené).
- Python skripty spouštěj z kořene projektu.

## Co kde je
| Soubor | K čemu |
|---|---|
| `app/index.html` | celá stránka i styly |
| `app/app.js` | let, čas, hlavní obrazovka, hledání, spojení s přestupem (`spoje`, `kartyC`, `svaz`), hlídání zpoždění, kalendář |
| `app/data.js` | letiště světa, skutečné lety, našeptávač |
| `app/pruvodce.js` | okno průvodce, záložky letišť u cesty s přestupem, prohlídka letadla a sedadla |
| `app/cesta.js` | Krok za krokem: výpočet časů (`odlet`, `prilet`), dohledání chybějícího letiště |
| `app/mapa.js` | Mapa terminálu: místnosti, karta, navigace, seznam míst |
| `app/pudorys.js` | půdorys: hledání trasy v mřížce 2 m, pokyny pro chůzi; `SEZ` = letiště se skutečnou mapou |
| `app/mapakres.js` | kreslení mapy, posun a přiblížení |
| `app/dopravci.js` | barvy ocasů |
| `app/pismo/` | přibalená písma (licence OFL): `text*` běžný text, `tabule*` úzké písmo pro časy, kódy a gaty (`--tab`) |
| `app/svet3d.js` | SESTAVENÝ 3D motor, needituj; zdroj je `motor/scena.js` a okolní soubory |
| `app/databaze.json` | ověřené údaje: `letiste`, `spolecnost`, `mapy` |
| `app/pudorys/*.json` | půdorysy z OpenStreetMap |
| `app/lety`, `cisla`, `real`, `letiste`, `svet`, `teren` | velká data: lety, stání, krajina |
| `data/osm` | výřezy OSM a skripty na půdorysy |
| `data/db` | podklady pro `databaze.json` |
| `data/letiste3d` | `osm.py KÓD…` nahradí ve 3D letišti (`app/real`) odhadnuté budovy a plochy skutečnými obrysy z OpenStreetMap; `--zpet` vrátí původní stav ze složky `puvodni` |
| `data/archiv` | skripty, kterými vznikla krajina a lety. Jen k nahlédnutí, chybí jim zdrojová data (desítky GB) |
| `ios/` | nedokončená aplikace pro iPhone, nikdy nesestavená, viz `ios/PRECTI.md` |
| `nastroje/server.mjs` | místní server a náhrada za prostředí Claude |

## Data letu
`{ cislo, dop, kod, typk, od:{iata,mesto,lat,lon,tz}, kam, dep, arr (ms UTC), t1,g1,t2,g2, depP, zpoz }`. Cesta s přestupem má u každého letu navíc `cesta` (společné id), `noha` (pořadí od 0) a `nohy`. Uloženo v localStorage: `mujlet.lety`, `mujlet.aktivni`, `mujlet.cesta.*`, `mujlet.db.*`.

`app/lety/*.json`: `[kam, volací znak, číslo, vzlet v minutách místního času, doba letu, dny (bit 0 = pondělí), typ, hladiny, rychlost, teplota, pojíždění před, po, počet záznamů]`. ET 863 Addis Abeba–Lusaka je doplněný ručně podle řádu, protože tam chybí přijímače.

## Přidání mapy dalšího letiště
1. Uživatel v prohlížeči otevře `https://api.openstreetmap.org/api/0.6/map?bbox=vlevo,dole,vpravo,nahoře` (nejvýš 50 000 bodů) a soubor uloží jako `data/osm/XXX.osm`. Overpass přes odkaz nefunguje.
2. V `data/osm/pudorys.py` přidej do `KON` počátek, body cesty (vchod, kontroly, pasy, zavazadla, východ) a do `pr` ty, které jsou jen odhad. Ve `vyrob.py` přidej funkci do `NOVE` (do které oblasti místo patří) a skupinu gatů.
3. V `data/db` přidej oblasti, trasy a ověřená místa se zdroji (vzor `add.py`). Id oblastí musí sedět s body a se skupinami gatů.
4. `python data/osm/vyrob.py XXX`, kód přidej do `SEZ` v `app/pudorys.js`, `npm run kontrola`, pak test s obrázkem.

Pozor: `data/db/mapy.py` přepíše celé `mapy` v `databaze.json`. Vždy po něm spusť `mapy2.py` a `add.py`.

## Pravidla
- Nic si nevymýšlej. Otevírací doby, ceny a časy jen ze zdroje, zdroj ulož do `zdroje`, datum do `overeno`. Odhad musí být v aplikaci označený.
- Žádná loga ani cizí značky, jen barvy.
- Mapa musí nést odkaz © OpenStreetMap (licence ODbL), lety pocházejí z adsb.lol (ODbL).
- Appka musí být plynulá na starším iPhonu a fungovat na šířce 375 bodů. Zkoušej 393 × 750, tolik má místa v aplikaci Claude.
- Klíče a `.env` nikdy neukládej do gitu.
- Neposílej nic na GitHub ani jinam, dokud o to uživatel neřekne.

## Živá verze v Claude
Appka běží jako soukromý artefakt „Můj let“, https://claude.ai/artifact/Jr1qrNrRFEQubRuqYYoC9N (slug `9083522d-f1dd-4600-98f0-77e4ee030af1`). Změny v této složce se do ní samy nepřenášejí.
- Máš-li nástroje pro artefakty: nejdřív zjisti aktuální verzi, pak nahraj jen změněné soubory (režim `patch`, cesty stejné jako v `app/`). Nemáš-li je, řekni uživateli, které soubory má poslat do chatu s Claude.
- Živá verze má navíc databázi (`letiste`, `mapy`, `spolecnost`), která má přednost před `databaze.json`, když není starší. Změnu ověřených údajů je potřeba zapsat i tam.
- Mraky (`oblacnost*`, `dest*`) v živé verzi třikrát denně obnovuje naplánovaná úloha. Tyhle soubory proto nenahrávej. Místně je obnoví `bash data/mraky/oblacnost.sh app`.

## Co zbývá
- Skutečné obrysy terminálů ve 3D má 32 letišť (seznam je ve složce `data/letiste3d/osm`). WRO, ADD, IST, ATH, SAW a BER mají jen zjednodušená stání, LGW stání nesedí k budovám, tam zůstal odhad.
- Varšava: gaty 1N až 4N nejsou v OSM, ceny MHD chybí, tip o lince S3 platí jen do 16. 1. 2027.
- Krakov, Stockholm, Vratislav, Lusaka a další letiště nemají v `databaze.json` údaje pro „Krok za krokem“, appka si je dohledá sama při prvním otevření.
- Místa kontrol v Krakově, Stockholmu, Vratislavi a Addis Abebě jsou odhad.
- Aplikace pro iPhone čeká na GitHub repozitář (sestavuje se tam, uživatel nemá Mac).
- Neověřeno: čtení letu ze skutečného kalendáře a chování na opravdovém iPhonu.
