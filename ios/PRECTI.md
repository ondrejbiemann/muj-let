# Můj let pro iPhone

Webová část (`web/`) běží celá z telefonu, `most/telefon.js` ji spojuje s nativní částí v `App/`. Zamknutou obrazovku kreslí `Zivot/`.

Složku `web/` tento balíček neobsahuje (240 MB). Kopíruje se z aplikace Můj let v Claude.

## Sestavení bez Macu
1. Soukromý repozitář na GitHubu s tímto obsahem a složkou `web/`.
2. Workflow „Sestavit aplikaci“ běží na počítači GitHubu s macOS a vytvoří `MujLet.ipa`.
3. Soubor `.ipa` se do iPhonu nahraje z Windows programem Sideloadly přes kabel a vlastní Apple ID.
4. V iPhonu: Nastavení, Obecné, VPN a správa zařízení, důvěřovat svému Apple ID. Na iOS 16 a novějším zapnout i Režim vývojáře (Soukromí a zabezpečení).

S bezplatným Apple ID platí podpis 7 dní, pak se nahraje znovu.
