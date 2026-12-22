#!/bin/bash
# Record two phones at once: a sender (phone A) and a receiver (phone B), coordinated through files in out/sync.
#   take_two_phones.sh <derived data> <UITests/Class/test_sender> <UITests/Class/test_receiver> <out dir> \
#                      <account A json> <account B json> <udid A> <udid B> [reset command]
# Writes out/a and out/b, each with raw.mov, rec-start.txt and marks.json. Edit both with the same segments.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
DD=$1; TA=$2; TB=$3; OUT=$4; AA=$5; AB=$6; UA=$7; UB=$8; RESET=${9:-}
rm -rf "$OUT"; mkdir -p "$OUT/a" "$OUT/b" "$OUT/sync"
[ -n "$RESET" ] && sh -c "$RESET"
"$HERE/run_ui_test.sh" run "$DD" "$TA" "$OUT/a" "$AA" "$UA" "$OUT/sync" > "$OUT/a/test.out" 2>&1 &
PA=$!
"$HERE/run_ui_test.sh" run "$DD" "$TB" "$OUT/b" "$AB" "$UB" "$OUT/sync" > "$OUT/b/test.out" 2>&1 &
PB=$!
while { [ ! -f "$OUT/sync/ready-a" ] || [ ! -f "$OUT/sync/ready-b" ]; } && kill -0 $PA 2>/dev/null && kill -0 $PB 2>/dev/null; do sleep 0.2; done
xcrun simctl io "$UA" recordVideo --codec=h264 --force "$OUT/a/raw.mov" > "$OUT/a/rec.log" 2>&1 &
RA=$!
xcrun simctl io "$UB" recordVideo --codec=h264 --force "$OUT/b/raw.mov" > "$OUT/b/rec.log" 2>&1 &
RB=$!
for w in a b; do
  for i in $(seq 1 100); do grep -q 'Recording started' "$OUT/$w/rec.log" 2>/dev/null && break; sleep 0.05; done
  python3 -c 'import time;print(time.time())' > "$OUT/$w/rec-start.txt"
done
sleep 0.5; touch "$OUT/sync/go"
wait $PB; wait $PA; sleep 0.5; kill -INT $RA $RB; wait $RA; wait $RB
tail -1 "$OUT/a/test.out"; tail -1 "$OUT/b/test.out"
