#!/bin/zsh
# usage: tl.sh <seconds> cmd...   run with a hard time limit (Blender ignores SIGALRM, so poll and kill)
# 2026-11-10: at the limit the whole tree is killed, children first. Before, only the command itself was killed and
# its own children lived on (the engine's --base-pass helper ran for an hour after a corpus timeout).
lim=$1; shift
killtree() { local c; for c in $(pgrep -P $1 2>/dev/null); do killtree $c; done; kill -9 $1 2>/dev/null; }
"$@" & pid=$!
( i=0; while kill -0 $pid 2>/dev/null; do sleep 1; i=$((i+1)); if [ $i -ge $lim ]; then echo "AB HANG killed after ${lim}s"; killtree $pid; break; fi; done ) &
wait $pid 2>/dev/null
