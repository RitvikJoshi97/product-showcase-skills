#!/bin/bash
# Build the scratch app's tests once, then run any one test on any simulator without rebuilding.
#   run_ui_test.sh build <scratch app dir> <scheme> <derived data dir>
#   run_ui_test.sh run <derived data dir> <Test/Method> <out dir> <account json> <simulator udid> [sync dir]
# Env: APP_ENV="KEY=VALUE;…" (launch environment for the app, e.g. API_BASE_URL=https://staging…/api/v1/).
set -u
case "$1" in
build)
  # Signed to run locally: an unsigned build has no entitlements (HealthKit etc. would show "access denied").
  cd "$2" && xcodebuild build-for-testing -scheme "$3" -destination "generic/platform=iOS Simulator" \
    -derivedDataPath "$4" CODE_SIGN_IDENTITY=- CODE_SIGNING_ALLOWED=YES CODE_SIGNING_REQUIRED=NO \
    CODE_SIGN_STYLE=Manual DEVELOPMENT_TEAM= PROVISIONING_PROFILE_SPECIFIER= > "$4/build-for-testing.log" 2>&1
  code=$?; grep -E ": error:|\*\* (TEST )?BUILD (SUCCEEDED|FAILED)" "$4/build-for-testing.log" | tail -5; exit $code ;;
run)
  DD=$2; TEST=$3; OUT=$4; ACCOUNT=$5; UDID=$6; SYNC=${7:-$4}; mkdir -p "$OUT"
  export TEST_RUNNER_ACCOUNT_EMAIL=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["email"])' "$ACCOUNT")
  export TEST_RUNNER_ACCOUNT_PASSWORD=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["password"])' "$ACCOUNT")
  export TEST_RUNNER_APP_ENV="${APP_ENV:-}" TEST_RUNNER_OUT_DIR="$OUT" TEST_RUNNER_SYNC_DIR="$SYNC"
  XR=$(ls "$DD"/Build/Products/*.xctestrun | head -1)
  xcodebuild test-without-building -xctestrun "$XR" -destination "id=$UDID" -only-testing:"$TEST" > "$OUT/xcodebuild.log" 2>&1
  code=$?; grep -E "error:|TEST EXECUTE (SUCCEEDED|FAILED)" "$OUT/xcodebuild.log" | tail -4; exit $code ;;
*) echo "usage: run_ui_test.sh build|run …"; exit 2 ;;
esac
