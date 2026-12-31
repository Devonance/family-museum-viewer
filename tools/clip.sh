#!/bin/bash
# does anything go through anything else? usage: bash tools/clip.sh [room ...]
cd "$(dirname "$0")/.."; export BLENDER_USER_RESOURCES="$(pwd -W 2>/dev/null || pwd)/source/blender_user"
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python tools/clip.py -- "$@" 2>&1 | grep -E "^(CLIP|ok|FAILED|[0-9]+ things)|Error|line "
