#!/bin/zsh
# usage: run.sh <tag> <code> ...   loop cuts on the saved Quadre result of each shape -> work/loopcut/<code>_<tag>.obj
HERE=${0:A:h}; H=${HERE:h}
W=${AB_WORK:-$H/work}
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
SRC_TAG=${SRC_TAG:-quadre047}
tag=$1; shift; mkdir -p $W/loopcut
for c in "$@"; do
  sym=$(python3 -c "import json;print(json.load(open('$W/input/$c.json'))['sym'] or 'off')")
  $B -b --factory-startup --python $HERE/loopcut.py -- $W/input/${c}_ref_world.obj 5000 $sym \
     $W/bench/${c}_${SRC_TAG}_q5000_sym${sym}.obj $W/loopcut/${c}_${tag}.obj 2>&1 | grep -E "LOOPCUT|Traceback|Error|line "
done
