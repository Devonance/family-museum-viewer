#!/bin/bash
# Every check the museum must pass before it may be published, all of them side by side: does anything touch, clip or hide anything else, in every room?
# usage: PLAYWRIGHT=<path to playwright/index.mjs> bash tools/check_all.sh [address]      (start tools/serve.py first). Writes source/checked.json, which tools/publish.py asks for.
cd "$(dirname "$0")/.."; U=${1:-http://127.0.0.1:8123/}; L=source/log/check; mkdir -p $L; rm -f $L/*.log source/checked.json
R=($(python -c "import json;print(*[r['id'] for r in json.load(open('assets/data/layout.json',encoding='utf8'))['rooms']])" | tr -d '\r'))
for k in 0 1 2; do P=(); for i in "${!R[@]}"; do [ $((i % 3)) = $k ] && P+=("${R[$i]}"); done
  ( bash tools/turn.sh browser:4 node tools/labels.mjs "$U" "${P[@]}" > $L/labels$k.log 2>&1 ) & ( bash tools/turn.sh browser:4 node tools/buttons.mjs "$U" "${P[@]}" > $L/buttons$k.log 2>&1 ) & ( bash tools/clip.sh "${P[@]}" > $L/clip$k.log 2>&1 ) & done
for v in 0 1 2 3; do for k in 1 2; do ( bash tools/turn.sh browser:4 node tools/hear.mjs "$U" $k/2 $v > $L/hear$v$k.log 2>&1 ) & done; done; ( python tools/voices.py --check > $L/voices.log 2>&1 ) &
( python tools/clear.py > $L/clear.log 2>&1 ) & wait
python tools/check_all.py "${#R[@]}"
