#!/bin/bash
# all props, four Blenders at a time: bash tools/props.sh [log folder]
cd "$(dirname "$0")/.."; export BLENDER_USER_RESOURCES="$(pwd -W 2>/dev/null || pwd)/source/blender_user"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; L=${1:-/tmp}
"$B" -b --factory-startup --python tools/props.py -- dutch_ship_medium tea_set_01 kite_shield > $L/p0.log 2>&1
python - <<'P' > $L/list.txt
import json; d = json.load(open("assets/data/layout.json", encoding="utf-8")); n = sorted({p["m"] for p in d["props"]} | {h["m"] for h in d["hung"]} | {"wooden_lantern_01"}); [print(*n[i::4]) for i in range(4)]
P
i=1; while read -r line; do "$B" -b --factory-startup --python tools/props.py -- $line > $L/p$i.log 2>&1 & i=$((i+1)); done < <(tr -d '\r' < $L/list.txt); wait; python tools/shrink.py; grep -hE "FAILED|Error" $L/p*.log
