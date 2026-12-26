#!/bin/bash
# Rendert Räume nacheinander und schreibt nach jedem Raum eine Zeile (Raum, Fehlercode, Sekunden).
# tools/atelier/reihe.sh /tmp/reihe.log old_town/alley old_town/market ...
log=$1; shift
cd "$(dirname "$0")/../.." || exit 1
for raum in "$@"; do
	beginn=$SECONDS
	python3 tools/atelier/room.py "$raum" > "$log.raum" 2>&1; code=$?
	grep -E "Boden|Error|ragt|nicht" "$log.raum" >> "$log"
	echo "$raum $code $((SECONDS-beginn))s" >> "$log"
	rm -f /tmp/atelier_"${raum//\//_}"_*
done
