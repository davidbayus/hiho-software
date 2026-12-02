#!/bin/zsh
# HIHO MOCAP: run the twelve headless tests against ANY Blender build + ANY HIHO zip.
# Written 2026-10-24 for the Blender 5.3 beta check (STATUS.md top bullet). Reuse at every Blender bump.
#
#   diagnostics/run_headless_suite.sh "/Applications/Blender 5.3 Beta.app/Contents/MacOS/Blender" SOFTWARE/hiho_mocap-1.5.10.zip 53
#   diagnostics/run_headless_suite.sh /Applications/Blender.app/Contents/MacOS/Blender          SOFTWARE/hiho_mocap-1.5.10.zip 52
#
# Each run gets a fresh isolated config (BLENDER_USER_RESOURCES) with the zip unpacked as the
# user_default extension, so David's real Blender settings are never touched. Needs the
# freemocap-env at the panel default path for test_capture_feedback (it is on David's Macs).
# Known since 10-24: test_env_prefs is STALE on every build (Record checks the Cameras box before
# the env path); a FAIL there alone is not a build problem.
#
# Fetching a new Blender build (the 10-24 recipe, all official):
#   curl -sL 'https://builder.blender.org/download/daily/?format=json&v=1'   -> pick platform darwin, architecture arm64, file_extension dmg, the version/risk_id you want
#   curl -O <url>  and  curl -O <url>.sha256 ; shasum -a 256 <dmg>  must equal the .sha256 file
#   hdiutil attach -nobrowse -readonly -mountpoint <dir> <dmg> ; ditto <dir>/Blender.app "/Applications/Blender X.Y Beta.app" ; hdiutil detach <dir>
#   Probe it with BLENDER_USER_RESOURCES=<scratch dir> so no real X.Y config is created before you decide to copy 5.2's settings.
set -u
BIN="$1"; ZIP="$2"; LABEL="${3:-run}"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
TESTS="$HERE/MOCAP_CALIBRATION_FILES"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/hiho_suite_${LABEL}_XXXX")"
CFG="$WORK/cfg"; LOGS="$WORK/logs"; UNZ="$WORK/unzipped"
mkdir -p "$CFG/extensions/user_default" "$LOGS" "$UNZ"
unzip -qo "$ZIP" -d "$UNZ"
ROOT="$(dirname "$(find "$UNZ" -maxdepth 2 -name blender_manifest.toml | head -1)")"
cp -R "$ROOT" "$CFG/extensions/user_default/hiho_mocap"
echo "Blender: $BIN"; "$BIN" --version | head -1
echo "zip: $ZIP"; echo "work: $WORK"
pass=0; fail=0
# Keeps every test off the real ~/.hiho_mocap/current_setup.json (1.5.10 remembers the setup there).
export HIHO_SETUP_MEMORY_FILE="$WORK/current_setup.json"
for t in test_env_prefs test_incomplete_take test_nan_guards test_bind_two_takes test_face_sync test_capture_feedback test_setup_memory test_rest_stance test_lock_feet_ankle test_steady_hands test_cleanup_store test_bake_batch; do
  log="$LOGS/$t.log"; start=$(date +%s)
  BLENDER_USER_RESOURCES="$CFG" perl -e 'alarm shift; exec @ARGV' 420 \
    "$BIN" --background --python-exit-code 1 --python "$TESTS/$t.py" > "$log" 2>&1
  rc=$?; secs=$(( $(date +%s) - start ))
  if [ $rc -eq 0 ]; then echo "PASS  $t  (${secs}s)"; pass=$((pass+1))
  else echo "FAIL  $t  rc=$rc (${secs}s)  -> $log"; fail=$((fail+1)); grep -nE 'Error|Traceback|assert' "$log" | head -6; fi
done
echo "SUMMARY[$LABEL]: $pass passed, $fail failed. logs: $LOGS"
