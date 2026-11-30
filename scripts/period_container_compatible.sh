#!/usr/bin/env bash
# Run only on an isolated disposable x86_64 Linux host.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
case_name=${1:?case required}; out=${2:?fresh evidence directory required}
repetitions=${3:-10}; comparison_seconds=${4:-120}
[[ "$repetitions" =~ ^[1-9][0-9]*$ && "$comparison_seconds" =~ ^[1-9][0-9]*$ ]] || exit 2
case "$case_name" in reorder_3|reorder_4|account|lazy01|twostage) ;; *) exit 2;; esac
environment_mode=${PERIOD_ENVIRONMENT_MODE:-new-host}
case "$environment_mode" in new-host|strict-reference) ;; *) echo 'Unknown PERIOD_ENVIRONMENT_MODE' >&2; exit 2;; esac
command -v python3 >/dev/null || { echo 'Python 3 is required for environment checks' >&2; exit 2; }
[[ ! -e "$out" && ! -L "$out" ]] || { echo 'Output exists'; exit 2; }
mkdir -p -- "$(dirname -- "$out")"; mkdir -- "$out"; out=$(cd "$out" && pwd -P)
work=''; stage=environment_profile
finish() {
  wrapper_code=$?
  trap - EXIT
  set +e
  printf '%s\n' "$wrapper_code" > "$out/wrapper_exit_code.txt"
  python3 - "$stage" "$wrapper_code" "$environment_mode" > "$out/wrapper_status.json" <<'PY'
import datetime,json,sys
print(json.dumps({'stage':sys.argv[1], 'exit_code':int(sys.argv[2]), 'environment_mode':sys.argv[3],
                  'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  'scope':'Wrapper process outcome; scientific completion requires the independent evidence audit.'},indent=2))
PY
  if [[ -n "$work" ]]; then rm -rf -- "$work"; fi
  if [[ "$wrapper_code" != 0 ]]; then printf 'Stopped during %s (exit %s); evidence: %s\n' "$stage" "$wrapper_code" "$out" >&2; fi
  exit "$wrapper_code"
}
trap finish EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
checker="$root/scripts/check_period_environment.py"
profile="$root/experiments/environment/period-reference.json"
pin=$(python3 "$checker" --profile "$profile" --print-pin upstream_commit)
image=$(python3 "$checker" --profile "$profile" --print-pin image)
upstream_url=$(python3 "$checker" --profile "$profile" --print-pin upstream_url)
cp -- "$profile" "$out/environment_profile.json"
printf '%s\n' "$pin" > "$out/upstream_commit.txt"
printf '%s\n' "$image" > "$out/image_digest.txt"
environment_flags=()
if [[ "$environment_mode" == strict-reference ]]; then environment_flags+=(--strict-reference); fi
stage=host_preflight
python3 "$checker" --profile "$profile" "${environment_flags[@]}" > "$out/host_environment.json"
work=$(mktemp -d)
stage=source_clone
timeout --kill-after=15 420 git clone -q "$upstream_url" "$work/upstream" > "$out/source_clone.txt" 2>&1
stage=source_checkout
git -C "$work/upstream" checkout -q --detach "$pin" >> "$out/source_clone.txt" 2>&1
[[ $(git -C "$work/upstream" rev-parse HEAD) == "$pin" ]]
stage=image_pull
timeout 420 docker pull "$image" > "$out/image_pull.txt" 2>&1
stage=image_inspect
docker image inspect "$image" > "$out/image_inspect.json"
stage=container
set +e
timeout 2200 docker run --rm --network none --privileged --hostname period-study \
 --mount "type=bind,src=$work/upstream,dst=/pinned,readonly" \
 --mount "type=bind,src=$checker,dst=/check_environment.py,readonly" \
 --mount "type=bind,src=$profile,dst=/reference.json,readonly" \
 --mount "type=bind,src=$root/scripts/run_period_compatible.py,dst=/compatible.py,readonly" \
 --mount "type=bind,src=$root/scripts/run_period_comparison.py,dst=/run_period_comparison.py,readonly" \
 --mount "type=bind,src=$root/scripts/run_period_pilot.py,dst=/run_period_pilot.py,readonly" \
 --mount "type=bind,src=$out,dst=/evidence" \
 "$image" bash -c 'set -euo pipefail; cp -a /pinned/. /workdir/PERIOD/; export ROOT_DIR=/workdir/PERIOD; export PATH="$ROOT_DIR/clang+llvm/bin:$PATH"; export LD_LIBRARY_PATH="$ROOT_DIR/clang+llvm/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"; cd "$ROOT_DIR"; { uname -a; clang --version; gcc --version; python3 --version; } > /evidence/versions.txt; check_flags=(); if [[ "$4" == strict-reference ]]; then check_flags+=(--strict-reference); fi; python3 /check_environment.py --scope container --profile /reference.json --root "$ROOT_DIR" "${check_flags[@]}" > /evidence/container_profile_check.json; grep -R -n "kpNumArray\|SHARE_ARRAY_SIZE" tool/staticAnalysis/DBDS-INSTRU --include="*.h" --include="*.cpp" --include="*.c" > /evidence/runtime_abi_source.txt || true; bash tool/install_staticAnalysis.sh > /evidence/instrumentation_build.txt 2>&1; python3 /compatible.py --case "$1" --output /evidence --repetitions "$2" --comparison-timeout "$3"' bash "$case_name" "$repetitions" "$comparison_seconds" "$environment_mode" \
 > "$out/container_console.txt" 2>&1
code=$?; set -e
printf '%s\n' "$code" > "$out/container_exit_code.txt"
cat "$out/container_console.txt"
if [[ "$code" == 0 ]]; then stage=finished; fi
exit "$code"
