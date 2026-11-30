#!/usr/bin/env bash
# Boot an actual immutable cloud image, then run PERIOD in its fixed kernel.
# Requires a disposable x86_64 Linux host with KVM, QEMU and cloud-image-utils.
set -euo pipefail
case_name=${1:?Usage: period_fixed_vm.sh boot_OR_CASE FRESH_OUTPUT_DIRECTORY}
case "$case_name" in boot|reorder_3|reorder_4|account|lazy01|twostage) ;; *) exit 2;; esac
out=${2:?fresh output directory required}
[[ ! -e "$out" && ! -L "$out" ]] || { echo 'Refuse to overwrite VM evidence' >&2; exit 2; }
mkdir -p -- "$(dirname -- "$out")"
mkdir -- "$out"
out=$(cd -- "$out" && pwd -P)
mkdir "$out/vm"
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
profile="$root/experiments/environment/period-fixed-vm.json"
work=$(mktemp -d)
stage=prerequisites
qemu_pid=''
ssh_ready=0
finish() {
  code=$?
  trap - EXIT
  set +e
  if [[ "$ssh_ready" == 1 ]]; then
    if timeout 120 "${ssh_command[@]}" 'sudo tar -C /var/tmp/cs340-fixed-evidence -czf - .' > "$work/guest-evidence.tgz" 2> "$out/vm/evidence_copy.stderr.txt"; then
      python3 - "$work/guest-evidence.tgz" "$out" <<'PY'
import shutil,sys,tarfile
from pathlib import Path,PurePosixPath
root=Path(sys.argv[2]).resolve()
with tarfile.open(sys.argv[1],'r:gz') as archive:
    for member in archive:
        relative=PurePosixPath(member.name)
        if relative.is_absolute() or '..' in relative.parts or member.issym() or member.islnk():
            raise SystemExit('Unsafe guest evidence path')
        target=root.joinpath(*relative.parts)
        if member.isdir(): target.mkdir(parents=True,exist_ok=True)
        elif member.isfile() and member.size<=50000000:
            target.parent.mkdir(parents=True,exist_ok=True)
            with archive.extractfile(member) as source, target.open('wb') as dest:
                shutil.copyfileobj(source,dest)
        else: raise SystemExit('Unsupported or oversized guest evidence')
PY
      copy_code=$?
    else
      copy_code=$?
    fi
    if [[ "$copy_code" != 0 && "$code" == 0 ]]; then code=$copy_code; stage=evidence_collection; fi
  fi
  if [[ -n "$qemu_pid" ]]; then
    kill "$qemu_pid" 2>/dev/null
    for attempt in $(seq 1 10); do kill -0 "$qemu_pid" 2>/dev/null || break; sleep 0.2; done
    kill -9 "$qemu_pid" 2>/dev/null
    wait "$qemu_pid" 2>/dev/null
  fi
  python3 - "$case_name" "$stage" "$code" > "$out/vm/host_exit.json" <<'PY'
import datetime,json,sys
print(json.dumps({'case':sys.argv[1],'stage':sys.argv[2],'exit_code':int(sys.argv[3]),
                  'finished_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2))
PY
  rm -rf -- "$work"
  printf 'Fixed-VM stage=%s exit=%s evidence=%s\n' "$stage" "$code" "$out"
  exit "$code"
}
trap finish EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
for command in python3 curl sha256sum qemu-system-x86_64 qemu-img cloud-localds ssh scp ssh-keygen tar timeout git; do
  command -v "$command" > /dev/null || { echo "Missing host prerequisite: $command" >&2; exit 2; }
done
[[ $(uname -s) == Linux && $(uname -m) == x86_64 ]]
[[ -r /dev/kvm && -w /dev/kvm ]] || { echo 'KVM device is not accessible; no VM experiment has run.' >&2; exit 2; }
cp -- "$profile" "$out/vm/profile.json"
git -C "$root" rev-parse HEAD > "$out/vm/study_commit.txt"
pin() { python3 - "$profile" "$1" <<'PY'
import json,sys
print(json.load(open(sys.argv[1]))[sys.argv[2]])
PY
}
stage=immutable_downloads
download() { curl --fail --location --proto '=https' --tlsv1.2 --retry 2 --max-time 900 --output "$2" "$1"; }
download "$(pin cloud_image_url)" "$work/base.img" > "$out/vm/image_download.txt" 2>&1
download "$(pin cloud_image_checksum_url)" "$out/vm/canonical_SHA256SUMS" >> "$out/vm/image_download.txt" 2>&1
download "$(pin cloud_image_manifest_url)" "$out/vm/canonical_packages.manifest" >> "$out/vm/image_download.txt" 2>&1
download "$(pin docker_url)" "$work/docker.tgz" > "$out/vm/docker_download.txt" 2>&1
python3 - "$profile" "$work" "$out/vm" <<'PY'
import hashlib,json,sys
from pathlib import Path
p=json.load(open(sys.argv[1]));work=Path(sys.argv[2]);out=Path(sys.argv[3])
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1048576),b''): h.update(chunk)
    return h.hexdigest()
rows={}
for key,path in [('cloud_image',work/'base.img'),('docker',work/'docker.tgz'),('cloud_image_manifest',out/'canonical_packages.manifest')]:
    observed=digest(path);expected=p[key+'_sha256']
    rows[key]={'sha256':observed,'expected_sha256':expected,'bytes':path.stat().st_size,'matched':observed==expected}
filename=p['cloud_image_url'].rsplit('/',1)[1]
checksums=[line.split() for line in (out/'canonical_SHA256SUMS').read_text().splitlines()]
canonical=next((row[0] for row in checksums if len(row)==2 and row[1].lstrip('*')==filename),None)
result={'files':rows,'canonical_image_sha256':canonical,'profile_sha256':digest(Path(sys.argv[1])),
        'verified':all(row['matched'] for row in rows.values()) and canonical==p['cloud_image_sha256']}
(out/'download_receipt.json').write_text(json.dumps(result,indent=2)+'\n')
if not result['verified']: raise SystemExit('Pinned VM download checksum mismatch')
PY
stage=vm_configuration
ssh-keygen -q -t ed25519 -N '' -f "$work/guest_key"
python3 - "$work" <<'PY'
from pathlib import Path
import json,sys
work=Path(sys.argv[1]);key=(work/'guest_key.pub').read_text().strip()
config={'users':['default'],'ssh_authorized_keys':[key],'ssh_pwauth':False,'disable_root':True,
        'package_update':False,'package_upgrade':False,
        'bootcmd':[['sh','-c','systemctl mask --now apt-daily.timer apt-daily-upgrade.timer apt-daily.service apt-daily-upgrade.service unattended-upgrades.service']],
        'write_files':[{'path':'/etc/apt/apt.conf.d/99cs340-no-updates','content':'APT::Periodic::Enable "0";\n'}]}
(work/'user-data').write_text('#cloud-config\n'+json.dumps(config,indent=2)+'\n')
(work/'meta-data').write_text('instance-id: cs340-fixed-vm\nlocal-hostname: cs340-fixed-vm\n')
PY
cloud-localds "$work/seed.img" "$work/user-data" "$work/meta-data"
qemu-img create -f qcow2 -F qcow2 -b "$work/base.img" "$work/overlay.qcow2" "$(pin disk_gib)G" > "$out/vm/overlay_creation.txt"
port=$(python3 - <<'PY'
import socket
with socket.socket() as s:
    s.bind(('127.0.0.1',0));print(s.getsockname()[1])
PY
)
qemu_command=(qemu-system-x86_64 -machine "$(pin qemu_machine),accel=kvm" -cpu "$(pin qemu_cpu)" \
  -smp "$(pin virtual_cpus)" -m "$(pin memory_mib)" -display none -monitor none -no-reboot \
  -drive "file=$work/overlay.qcow2,if=virtio,format=qcow2" -drive "file=$work/seed.img,if=virtio,format=raw" \
  -netdev "user,id=net0,hostfwd=tcp:127.0.0.1:$port-:22" -device virtio-net-pci,netdev=net0 \
  -serial "file:$out/vm/serial.log")
python3 - "$profile" "${qemu_command[@]}" > "$out/vm/host_configuration.json" <<'PY'
import datetime,hashlib,json,platform,subprocess,sys
from pathlib import Path
profile=Path(sys.argv[1]);qemu=subprocess.check_output(['qemu-system-x86_64','--version'],text=True)
print(json.dumps({'host_platform':platform.platform(),'qemu_version':qemu,'qemu_argv':sys.argv[2:],
                  'acceleration':'kvm','profile_sha256':hashlib.sha256(profile.read_bytes()).hexdigest(),
                  'captured_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2))
PY
ssh_command=(ssh -i "$work/guest_key" -p "$port" -o BatchMode=yes -o IdentitiesOnly=yes \
  -o StrictHostKeyChecking=accept-new -o "UserKnownHostsFile=$work/known_hosts" \
  -o ConnectTimeout=5 -o ServerAliveInterval=20 -o ServerAliveCountMax=3 ubuntu@127.0.0.1)
stage=guest_boot
"${qemu_command[@]}" > "$out/vm/qemu_stdout.txt" 2> "$out/vm/qemu_stderr.txt" &
qemu_pid=$!
for attempt in $(seq 1 100); do
  kill -0 "$qemu_pid" 2>/dev/null || { echo 'QEMU exited before guest SSH became available' >&2; exit 2; }
  if "${ssh_command[@]}" true >> "$out/vm/ssh_boot.txt" 2>&1; then ssh_ready=1; break; fi
  sleep 3
done
[[ "$ssh_ready" == 1 ]] || { echo 'Guest SSH readiness timed out' >&2; exit 2; }
timeout 360 "${ssh_command[@]}" 'sudo cloud-init status --wait' > "$out/vm/cloud_init_status.txt" 2>&1
stage=guest_payload
tar --exclude=__pycache__ --exclude='*.pyc' -C "$root" -czf "$work/study.tgz" scripts experiments/environment
sha256sum "$work/study.tgz" > "$out/vm/study_payload.sha256"
"${ssh_command[@]}" 'mkdir -p study'
timeout 180 "${ssh_command[@]}" 'tar -xzf - -C study' < "$work/study.tgz"
timeout 180 "${ssh_command[@]}" 'cat > study/docker.tgz' < "$work/docker.tgz"
stage=guest_execution
timeout --kill-after=30 3600 "${ssh_command[@]}" "sudo bash study/scripts/period_fixed_vm_guest.sh '$case_name'" \
  > "$out/vm/guest_console.txt" 2>&1
stage=finished
