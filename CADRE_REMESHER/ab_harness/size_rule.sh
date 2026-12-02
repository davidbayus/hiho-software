#!/bin/zsh
# usage: size_rule.sh [code ...]   reads Exoside's and Quadre's saved bench results (default: every shape with both)
HERE=${0:A:h}
W=${AB_WORK:-$HERE/work}
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
TAG=${NEW_TAG:-quadre047}
O=$W/size_rule; mkdir -p $O
codes=("$@")
if (( $#codes == 0 )); then
  for f in $W/bench/*_exoside_q5000_*.obj; do codes+=(${${f:t}%%_exoside*}); done
fi
for c in $codes; do
  ex=($W/bench/${c}_exoside_q5000_*.obj(N)); qd=($W/bench/${c}_${TAG}_q5000_*.obj(N))
  [[ -f $W/input/${c}_ref_world.obj && $#ex -gt 0 ]] || { echo "skip $c"; continue }
  $B -b --factory-startup --python $HERE/size_rule.py -- $O/$c.npz $W/input/${c}_ref_world.obj 5000 $ex $qd 2>&1 | grep -E "SIZE RULE|Traceback|Error"
done
