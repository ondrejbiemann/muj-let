#!/bin/bash
cd /home/claude/adsb
for d in 20 19 18 17 16 15 14 27 26 13 12 11 10 09; do
 T=v2026.12.$d-planes-readsb-prod-0; B=https://github.com/adsblol/globe_history_2026/releases/download/$T/$T.tar
 [ -s d$d.pkl ] && continue
 (for p in aa ab ac ad; do curl -fsSL --retry 3 $B.$p || break; done) 2>/dev/null | python3 lety.py $d d$d.pkl >> log.txt 2>&1
done
echo HOTOVO >> log.txt
