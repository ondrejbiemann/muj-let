#!/bin/bash
# Zkopíruje aktuální webovou část do projektu pro iPhone.
set -e; cd "$(dirname "$0")"; mkdir -p web
tar -C ../app --exclude=smery.json --exclude=trasy -cf - . | tar -C web -xf -
du -sh web
