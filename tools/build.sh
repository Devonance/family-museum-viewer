#!/bin/bash
# all rooms (or the ones named), three Blenders side by side. usage: tools/build.sh <samples> [room ...]
cd "$(dirname "$0")/.."; export BLENDER_USER_RESOURCES="$(pwd -W 2>/dev/null || pwd)/source/blender_user"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; S=$1; shift; mkdir -p source/log
R=("$@"); [ ${#R[@]} = 0 ] && R=($(python -c "import json;print(*[r['id'] for r in json.load(open('assets/data/layout.json',encoding='utf8'))['rooms']])"))
N=3; for k in 0 1 2; do L=(); for i in "${!R[@]}"; do [ $((i % N)) = $k ] && L+=("${R[$i]}"); done; [ ${#L[@]} -gt 0 ] && "$B" -b --factory-startup --python tools/build.py -- --samples $S "${L[@]}" > source/log/build$k.log 2>&1 & done; wait
grep -hE "^ROOM|FAILED|Error" source/log/build*.log; python tools/pack.py ${@:1}
