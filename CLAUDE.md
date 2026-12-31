# Můj let

Osobní webová aplikace pro telefon: 3D let podle skutečných dat, průvodce letištěm (kdy přijet, kontroly, gate, přestup, cesta do města), mapa terminálu s navigací a hledání letů i s přestupem. Čisté HTML, CSS a JavaScript bez frameworku a bez sestavení, jen 3D motor se skládá přes esbuild.

## Jak mluvit s uživatelem
- Česky, tykej. Odpovědi krátké, nejdřív výsledek. Není programátor, nevysvětluj nástroje.
- Texty v aplikaci: česky, tykání, krátké věty, žádné pomlčky uvnitř vět, žádná technická slova.

## Spuštění
- `npm install`, `npm start` → http://localhost:5173. `npm start -- --sit` zpřístupní appku i telefonu na stejné Wi-Fi.
- Hledání na webu potřebuje `.env` s `ANTHROPIC_API_KEY` (vzor `.env.priklad`). Bez něj funguje vše ostatní.
- `npm run kontrola` po každé změně (syntaxe, JSON, mapy). `npm run motor` po změně ve složce `motor/`.
- Testy: `pip install playwright pillow`, `playwright install chromium`, pak `python testy/mapa.py prgC,addT`, `python testy/navigace.py addT`, `python testy/prestup.py`, `python testy/doprava.py prilet,vieP,berP,bruP` (cesta k dopravě po příletu). Obrázky jsou v `testy/vystup/`, vždy se na ně podívej. Na Windows nastav `PYTHONUTF8=1` (terminál ve VS Code to má nastavené).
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
| `app/okoli.js` | cesta od východu z terminálu k zastávce, vlaku, metru a taxi po příletu: načtení okolí, hledání trasy po chodnících, výběr zastávky podle řádku dopravy, pokyny pro chůzi |
| `app/okoli/0.json` až `3.json` | okolí terminálů z OpenStreetMap (chodníky, východy, zastávky s linkami, taxi), 53 letišť rozdělených podle součtu kódu jako lety. Víc souborů být nesmí |
| `app/dopravci.js` | barvy ocasů |
| `app/pismo/` | přibalená písma (licence OFL): `text*` běžný text, `tabule*` úzké písmo pro časy, kódy a gaty (`--tab`) |
| `app/svet3d.js` | SESTAVENÝ 3D motor, needituj; zdroj je `motor/scena.js` a okolní soubory |
| `app/databaze.json` | ověřené údaje: `letiste`, `spolecnost`, `mapy` |
| `app/pudorys/*.json` | půdorysy z OpenStreetMap |
| `app/lety`, `cisla`, `real`, `letiste`, `svet`, `teren` | velká data: lety, stání, krajina |
| `data/osm` | výřezy OSM a skripty na půdorysy |
| `data/db` | podklady pro `databaze.json` |
| `data/okoli` | `okoli.py KÓD…` stáhne okolí letiště z Overpass a vyrobí `app/okoli`; `--cile N` přidá nejčastější cíle z Prahy a Vídně, `--vse` znovu vyrobí vše stažené, `--znovu` stáhne znovu, `--obr SLOŽKA` nakreslí náhledy tras. `stazeno` = stažená data, `hotove` = jednotlivá letiště |
| `data/letiste3d` | `osm.py KÓD…` vezme 3D letiště (`app/real`) z OpenStreetMap: budovy a plochy, u letišť s vymyšlenou řadou stání i stání a pojezdové čáry; `--cele` to samé zkusí u každého letiště, `--zpet` vrátí původní stav ze složky `puvodni`. `over.mjs KÓD…` ověří, že motor najde trasu, `trasa.mjs KÓD > t.json` a `trasa.py t.json obr.png` nakreslí trasy shora a vypíší metry mimo dlažbu |
| `app/zem/*.json` | skutečný pohyb po zemi z adsb.lol: u letiště `o` odlety a `p` přílety podle volacího znaku `[x, y, kolikrát tam stál, z kolika dnů, dráha, kolikrát, z kolika]`, `a` stání, kde společnost stojí nejčastěji. `t` čtverce 25 m se směry, kudy letadla opravdu pojíždějí. Motor podle toho postaví letadlo na skutečné stání, vybere skutečnou dráhu a vede trasu po používaných čarách, appka pod letem píše, co je skutečné a co odhad (`zemT` v `app.js`) |
| `data/zem` | `vse.sh složka dny…` přečte den záznamů adsb.lol (asi 3,5 GB, jen proudem) a uloží pohyb po zemi, `shrn.py složka` z toho udělá `app/zem`, `over.mjs` ověří, že motor trasy pořád najde, `kresli.mjs KÓD > t.json` a `kresli.py t.json obr.png` nakreslí trasy přes skutečný provoz. Po větší změně stání v `app/real` pusť `shrn.py` znovu |
| `data/archiv` | skripty, kterými vznikla krajina a lety. Jen k nahlédnutí, chybí jim zdrojová data (desítky GB) |
| `app/sw.js`, `app/manifest.webmanifest`, `app/ikona-*.png` | přidání na plochu telefonu a chod bez připojení; zapne se jen na vlastní adrese s https, uvnitř Claude ne. Ikonu kreslí `data/ikona/ikona.py` |
| `ios/` | nedokončená aplikace pro iPhone, nikdy nesestavená, viz `ios/PRECTI.md` |
| `nastroje/server.mjs` | místní server a náhrada za prostředí Claude |
| `server/tabule.js` | čte odletové a příletové tabule letišť (zatím `PRG` a `VIE`): gate, terminál, přepážky, pás se zavazadly, zpoždění. Adresa `/tabule?letiste=&smer=o|p&druhe=&cas=`. Místní server ji má v sobě, na internet se nasadí jako Cloudflare Worker (soubor je hotový Worker). Appka ji volá v `tabule()` v `app.js`, adresu serveru bere z `window.MUJLET_SERVER`. Další letiště = další položka v `ZDROJE`. Stejný server má i `/poloha?znak=` (živá poloha letadla podle volacího znaku z adsb.lol, appka podle ní v `poloha()` posune čas odletu a příletu) a `/kurzy` (denní kurzy ČNB pro řádek o měně v `cesta.js`). Gate a terminál jde v kartě přepsat klepnutím (`rucne` u letu). Jsou to data z webů letišť, ne oficiální rozhraní, mohou se změnit |

## Data letu
`{ cislo, dop, kod, typk, od:{iata,mesto,lat,lon,tz}, kam, dep, arr (ms UTC), t1,g1,t2,g2, depP, zpoz }`. Cesta s přestupem má u každého letu navíc `cesta` (společné id), `noha` (pořadí od 0) a `nohy`. Uloženo v localStorage: `mujlet.lety`, `mujlet.aktivni`, `mujlet.cesta.*`, `mujlet.db.*`, `mujlet.uvod` (úvodní obrazovka už byla vidět). Úvod se ukazuje při každém spuštění a nabízí poslední lety, v jedné kartě prohlížeče jen jednou (`sessionStorage mujlet.uvodS`, testy si ho nastavují).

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
- Živá verze smí mít nejvýš 512 souborů a má jich přesně 512, další nový soubor se nevejde bez sloučení jiných. Nové složky s daty proto děl do pár větších souborů (`app/zem` jich má 6). Soubory pro plochu telefonu (`sw.js`, `manifest.webmanifest`, `ikona-*.png`) v živé verzi nejsou a nenahrávej je tam, uvnitř Claude se nepoužijí.
- Mraky (`oblacnost*`, `dest*`) v živé verzi třikrát denně obnovuje naplánovaná úloha. Tyhle soubory proto nenahrávej. Místně je obnoví `bash data/mraky/oblacnost.sh app`.

## Co zbývá
- Čas cesty na letiště z aktuální polohy (`Spočítat z místa, kde teď jsem` v kroku za krokem) je jen odhad ze vzdálenosti vzdušnou čarou, poloha neopouští telefon. Přesný čas by chtěl mapovou službu přes vlastní server. Uvnitř Claude poloha nejspíš nepůjde.
- Směr kamerou (`Okoli.kamera`, tlačítko `Ukázat směr kamerou` u cesty k dopravě po příletu): šipka přes obraz kamery podle polohy a kompasu. Tlačítko je vidět jen na vlastní adrese s https, uvnitř Claude ne. Vyzkoušeno jen s falešnou kamerou, polohou a kompasem v testu, na opravdovém telefonu ne. Uvnitř terminálu zatím není.
- Hledání podle čísla letu: asi čtvrtina letů v `app/lety` číslo nemá (Ryanair skoro žádný, volací znak se s číslem neshoduje). Appka pak chce k číslu trasu (`FR 4326 Praha Londýn`), nabídne lety na ní a číslo připíše k vybranému. Údaje pro „Krok za krokem“ u letišť mimo `databaze.json` se bez Claude nedohledají, chtělo by to vlastní server s klíčem.
- Cesta k dopravě po příletu: Frankfurt, Düsseldorf, Madrid T4, Mnichov T2 a Bangkok mají u části zastávek jen směr a vzdálenost vzduchem, protože cesta vede vnitřkem budovy a v OpenStreetMap není (appka to píše). Vídeň vede k taxi kus po silnici. Okem jsou zkontrolované jen PRG, VIE, BER, BRU, CPH, HAM, FRA, KRK, AMS, CDG a LHR, ostatní jen podle výpisu skriptu. Čísla linek jsou z OpenStreetMap, stav 29. 12. 2026, po čase pusť `okoli.py --vse --znovu`.
- Skutečné stání, dráha a provoz na pojezdových drahách: data jsou jen tam, kde adsb.lol vidí letadla na zemi (Stockholm například chybí). Krajina těsně kolem 47 letišť (`app/kraje.json`) je vygenerovaná a jen z jedné strany letiště. Když se tam doopravdy létá jinak (Praha skoro vždy z dráhy 24), má přednost skutečná dráha a krajina kolem je pak jen přibližná (`proLet` v `motor/letiste3d.js`). Ručně postavená Praha zůstala jen pro ukázkový let a pro start z dráhy 06. Trasa pojíždění je vypočtená, jen dává přednost čarám a směrům, kudy letadla opravdu jezdí. Gate, přepážky a pás se zavazadly bere appka z tabulí letišť (`server/tabule.js`), zatím jen Praha a Vídeň a jen s vlastním serverem. Uvnitř Claude to nejde, tam se appka ven nedostane. Další letiště je potřeba přidat po jednom.
- 3D letiště: pole `osm` v `app/real` říká, odkud letiště je (2 = celé z OpenStreetMap, 1 = jen budovy a plochy, chybí = odhad). AMS, LIS, BRU, MXP, STN a BRQ mají v OSM málo stání, zůstaly na 1. LGW je odhad. Další letiště podle provozu se dají přidávat dávkou, vždy s kontrolou `over.mjs`.
- Varšava: gaty 1N až 4N jsou jen odhad polohy (appka to píše), ceny MHD chybí, tip o lince S3 platí jen do 16. 1. 2027.
- Frankfurt má mapu jen pro Terminál 1. Terminál 3 (gaty G, H, J) chybí, appka u něj ukáže obecný postup. Gaty Z11 až Z25 a část kontrol jsou odhad.
- Amsterdam: místa kontrol a výdeje zavazadel jsou odhad, web letiště nejde číst strojově. Curych: odhad je jen výdej zavazadel.
- Projekt je na GitHubu ve veřejném repozitáři `https://github.com/ondrejbiemann/muj-let` (větev `main`, poprvé nahráno 29. 12. 2026). V uložených verzích je místo e-mailu skrytá adresa GitHubu, je nastavená i pro další verze. Místní větev `zaloha-pred-github` má původní historii a na GitHub nepatří. `.github/workflows/web.yml` po každém nahrání změn v `app/` vystaví appku na `https://ondrejbiemann.github.io/muj-let/` (Pages jsou zapnuté, 29. 12. 2026 ověřeno, že se web načte bez chyb). Tabule letišť běží na Cloudflare v účtu uživatele: `https://muj-let-tabule.muj-let.workers.dev` (nasazeno 30. 12. 2026, `cd server && npx wrangler deploy`, přihlášení `npx wrangler login` potvrdí uživatel v prohlížeči). Appka tu adresu použije sama, když běží na `*.github.io` (`SRV` v `app.js`). `sw.js` bere stránku a kód nejdřív ze sítě, aby web ukazoval poslední verzi. Další nahrání na GitHub vždy až na pokyn.
- Údaje pro „Krok za krokem“ má `databaze.json` pro 48 letišť. 38 velkých evropských přibylo 30. 12. 2026 dávkou z webů letišť a dopravců, jednotlivé záznamy jsou v `data/db/letiste/*.json` a jsou i v živé databázi (kromě ARN, tam zůstal starší záznam appky). Co nešlo ověřit, je prázdné: Atény, Budapešť a Sabiha Gökçen mají jen dopravu do města, Paříž CDG, Kodaň a část Lisabonu a Istanbulu stojí na Wikivoyage, Bergamo a Porto na neoficiálních webech. Orly a Birmingham chybí, nebyl spolehlivý zdroj. Britská letiště mají v `N` krok pasy bez textu. Ostatní letiště (Vratislav, Lusaka…) si appka dohledá jen uvnitř Claude.
- Místa kontrol v Krakově, Stockholmu, Vratislavi a Addis Abebě jsou odhad.
- Aplikace pro iPhone čeká na GitHub repozitář (sestavuje se tam, uživatel nemá Mac).
- Neověřeno: čtení letu ze skutečného kalendáře a chování na opravdovém iPhonu.
