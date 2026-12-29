# Můj let: jak pokračovat ve VS Code

1. Rozbal složku `muj-let` do počítače.
2. Nainstaluj [Node.js](https://nodejs.org) (verze LTS) a ve VS Code rozšíření **Claude Code** od Anthropicu.
3. Ve VS Code otevři složku `muj-let` (Soubor, Otevřít složku).
4. V terminálu VS Code napiš `npm install` a pak `npm start`. Appka se otevře na adrese http://localhost:5173.
5. Otevři panel Claude Code a piš jako v chatu, třeba: „Přidej mapu letiště Dubaj.“ Claude si sám přečte soubor `CLAUDE.md`, kde je celý projekt popsaný.

**Hledání letů na webu** chce v počítači vlastní klíč k API: zkopíruj `.env.priklad` jako `.env` a vlož ho tam. Platí se zvlášť podle spotřeby. Bez klíče funguje všechno ostatní.

**Appka v telefonu** se změnami v počítači sama nezmění. Na telefonu na stejné Wi-Fi ji uvidíš, když spustíš `npm start -- --sit`.
