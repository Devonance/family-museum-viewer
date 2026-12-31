#!/bin/bash
# wait for a turn on something the PC can only do so much of at once. usage: tools/turn.sh <blender:1|browser:2|kokoro:1> command...
D="$(cd "$(dirname "$0")/.." && pwd)/source/locks"; mkdir -p "$D"; n=${1%%:*}; k=${1##*:}; shift
while :; do for i in $(seq 1 $k); do L="$D/$n.$i"; if mkdir "$L" 2>/dev/null; then echo $$ > "$L/pid"; trap 'rm -rf "$L"' EXIT; "$@"; exit $?; fi; p=$(cat "$L/pid" 2>/dev/null); [ -n "$p" ] && ! kill -0 $p 2>/dev/null && rm -rf "$L"; done; sleep 3; done
