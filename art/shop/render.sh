#!/bin/sh
# Render and pixelize one shop outfit model (art/models/shop_<name>.py), then make the artist's east picture.
#   sh art/shop/render.sh gilded_duelist
set -e
cd "$(dirname "$0")/../.."
BLENDER="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
"$BLENDER" -b --factory-startup --python art/pipeline/render_creature.py -- "shop_$1" 2>&1 | grep -E "rendered|Error|Traceback|File \"" || true
python art/pipeline/pixelize.py "shop_$1" | tail -2
python art/sketches/gridview.py "art/output/shop_$1/frames/E_0.png" ".local/review/sh5/shop_$1_grid.png" 12 16,16,64,64
