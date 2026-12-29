#!/bin/bash
# Skutecny pohyb letadel po zemi z adsb.lol (ODbL). Kazdy den ma asi 3,5 GB, nic se neuklada, jen se cte za behu.
# pouziti z korene projektu: bash data/zem/vse.sh slozka_mimo_projekt 27 26 20 ...   (dny prosince 2026), potom python data/zem/shrn.py slozka_mimo_projekt
O=$1; shift; mkdir -p "$O"
for d in "$@"; do
 [ -s "$O/d$d.pkl" ] && continue
 T=v2026.12.$d-planes-readsb-prod-0; B=https://github.com/adsblol/globe_history_2026/releases/download/$T/$T.tar
 (for p in aa ab ac ad; do curl -fsSL --retry 3 $B.$p || break; done) 2>/dev/null | PYTHONUTF8=1 python data/zem/zem.py "$O/d$d.tmp" && mv "$O/d$d.tmp" "$O/d$d.pkl"
done
