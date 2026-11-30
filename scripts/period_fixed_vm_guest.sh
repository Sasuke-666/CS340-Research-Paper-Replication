#!/usr/bin/env bash
# Runs only inside the disposable VM prepared by period_fixed_vm.sh.
set -euo pipefail
case_name=${1:?case required}
case "$case_name" in boot|reorder_3|reorder_4|account|lazy01|twostage) ;; *) exit 2;; esac
[[ $EUID == 0 ]] || { echo 'Run the VM guest setup with sudo' >&2; exit 2; }
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
profile="$root/experiments/environment/period-fixed-vm.json"
out=/var/tmp/cs340-fixed-evidence
mkdir -p "$out/vm"
stage=kernel_before
finish() {
  code=$?
  trap - EXIT
  set +e
  if declare -F kernel_record > /dev/null; then
    kernel_record "$out/vm/guest_after.json"
    after_code=$?
    if [[ "$after_code" != 0 && "$code" == 0 ]]; then code=$after_code; stage=kernel_after; fi
  fi
  journalctl -u cs340-docker --no-pager > "$out/vm/docker_daemon.log" 2>&1
  cp /var/log/cloud-init-output.log "$out/vm/cloud_init_output.log" 2>/dev/null
  python3 - "$stage" "$code" > "$out/vm/guest_exit.json" <<'PY'
import json,sys
print(json.dumps({'stage':sys.argv[1],'exit_code':int(sys.argv[2])},indent=2))
PY
  exit "$code"
}
trap finish EXIT
read_pin() { python3 - "$profile" "$1" <<'PY'
import json,sys
print(json.load(open(sys.argv[1]))[sys.argv[2]])
PY
}
kernel=$(read_pin kernel_release)
docker_version=$(read_pin docker_version)
image=$(read_pin period_image)
[[ $(uname -r) == "$kernel" ]] || { echo 'The booted VM kernel differs from its image profile' >&2; exit 2; }
# Disable periodic upgrades before setup; no apt update/install/upgrade is used.
systemctl mask --now apt-daily.timer apt-daily-upgrade.timer apt-daily.service apt-daily-upgrade.service unattended-upgrades.service
apt-mark hold "linux-image-$kernel" "linux-modules-$kernel" linux-image-virtual > "$out/vm/kernel_holds.txt"
dpkg-query -W > "$out/vm/guest_packages.txt"
kernel_record() {
  python3 - "$profile" "$1" <<'PY'
import hashlib,json,platform,subprocess,sys
from pathlib import Path
p=json.load(open(sys.argv[1]))
k=platform.release()
binary=Path('/boot/vmlinuz-'+k)
version=subprocess.check_output(['dpkg-query','-W','-f=${Version}','linux-image-'+k],text=True).strip()
release=Path('/etc/os-release').read_text()
os_fields={key:value.strip('"') for key,value in (line.split('=',1) for line in release.splitlines() if '=' in line)}
data={'kernel_release':k,'kernel_version':platform.version(),'kernel_package_version':version,
      'kernel_binary_sha256':hashlib.sha256(binary.read_bytes()).hexdigest(),
      'os_release':release,
      'os_matches_profile':os_fields.get('ID')=='ubuntu' and os_fields.get('VERSION_ID')==p['guest_os_version'],
      'kernel_matches_profile':k==p['kernel_release'] and version==p['kernel_package_version']}
Path(sys.argv[2]).write_text(json.dumps(data,indent=2)+'\n')
if not data['kernel_matches_profile'] or not data['os_matches_profile']: raise SystemExit('Guest OS/kernel/package differs from profile')
PY
}
kernel_record "$out/vm/guest_before.json"
printf 'CS340_FIXED_VM_BOOT %s\n' "$(uname -r)" > /dev/ttyS0
stage=docker_install
docker_archive="$root/docker.tgz"
printf '%s  %s\n' "$(read_pin docker_sha256)" "$docker_archive" | sha256sum -c - > "$out/vm/docker_archive_check.txt"
tar -xzf "$docker_archive" -C /usr/local/bin --strip-components=1
cat > /etc/systemd/system/cs340-docker.service <<'UNIT'
[Unit]
Description=Disposable pinned Docker engine for the CS340 experiment
After=network-online.target
Wants=network-online.target
[Service]
Environment=PATH=/usr/local/bin:/usr/local/sbin:/usr/sbin:/usr/bin:/sbin:/bin
ExecStart=/usr/local/bin/dockerd --iptables=false --ip6tables=false --bridge=none --ip-forward=false --storage-driver=overlay2
Delegate=yes
LimitNOFILE=1048576
LimitNPROC=infinity
TasksMax=infinity
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl start cs340-docker
for attempt in $(seq 1 30); do
  if docker info > /dev/null 2>&1; then break; fi
  sleep 1
done
docker version --format '{{json .}}' > "$out/vm/docker_version.json"
[[ $(docker version --format '{{.Server.Version}}') == "$docker_version" ]]
docker info --format '{{json .}}' > "$out/vm/docker_info.json"
python3 "$root/scripts/check_period_environment.py" > "$out/vm/guest_host_preflight.json"
stage=container_boot
timeout --kill-after=15 600 docker pull "$image" > "$out/vm/boot_image_pull.txt" 2>&1
docker image inspect "$image" > "$out/vm/boot_image_inspect.json"
docker run --rm --network none "$image" uname -r > "$out/vm/container_kernel.txt"
[[ $(cat "$out/vm/container_kernel.txt") == "$kernel" ]]
if [[ "$case_name" != boot ]]; then
  stage=measurement
  # The fixed VM kernel is enforced here; the old Azure reference remains an
  # independent historical profile in the unchanged container wrapper.
  PERIOD_ENVIRONMENT_MODE=new-host bash "$root/scripts/period_container_compatible.sh" \
    "$case_name" "$out/measurement" "$(read_pin repetitions_per_method)" "$(read_pin comparison_timeout_seconds)"
fi
stage=kernel_after
kernel_record "$out/vm/guest_after.json"
python3 - "$out/vm/guest_before.json" "$out/vm/guest_after.json" <<'PY'
import json,sys
a,b=[json.load(open(p)) for p in sys.argv[1:]]
if a!=b: raise SystemExit('Kernel changed during the experiment')
PY
stage=finished
