#!/bin/bash
# Record one phone: run the clip test, start simctl's recording when the test is ready, stop when it ends.
#   take_clip.sh <derived data> <UITests/Class/test_clip> <out dir> <account json> <simulator udid> [reset command]
# Writes raw.mov, rec-start.txt (wall time when simctl said "Recording started") and marks.json for edit_recording.py.
set -u
HERE=$(cd "$(dirname "$0")" && pwd); DD=$1; TEST=$2; OUT=$3; ACCOUNT=$4; UDID=$5; RESET=${6:-}
rm -rf "$OUT"; mkdir -p "$OUT"
[ -n "$RESET" ] && sh -c "$RESET"                     # delete what a previous take created
"$HERE/run_ui_test.sh" run "$DD" "$TEST" "$OUT" "$ACCOUNT" "$UDID" > "$OUT/test.out" 2>&1 &
TP=$!
while [ ! -f "$OUT/ready" ] && kill -0 $TP 2>/dev/null; do sleep 0.2; done
xcrun simctl io "$UDID" recordVideo --codec=h264 --force "$OUT/raw.mov" > "$OUT/rec.log" 2>&1 &
RP=$!
for i in $(seq 1 100); do grep -q 'Recording started' "$OUT/rec.log" 2>/dev/null && break; sleep 0.05; done
python3 -c 'import time;print(time.time())' > "$OUT/rec-start.txt"
sleep 0.5; touch "$OUT/go"
wait $TP; sleep 0.5; kill -INT $RP; wait $RP
tail -1 "$OUT/test.out"
