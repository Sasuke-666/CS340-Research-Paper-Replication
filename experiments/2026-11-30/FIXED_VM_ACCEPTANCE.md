# Fixed-kernel VM acceptance — 30 November 2026

Status: registered before the workflow measurements. This is a new engineering
acceptance scope. Historical paper-replication measurements remain unchanged.

## Purpose and fixed environment

The earlier Docker execution fixed its userland and compilers but inherited
whichever kernel the host provided. This acceptance actually boots the
hash-verified Canonical Ubuntu 24.04 cloud image from release-20261017 in a fresh
QEMU/KVM virtual machine. Its installed kernel is **6.8.0-147-generic**, package
version **6.8.0-147.147**. The guest performs no package installation or upgrade;
automatic apt services are disabled and its installed kernel packages are held.
The kernel binary digest is checked before and after the measurement.

The exact image URL, image SHA256, official package-manifest SHA256, guest kernel,
Docker static distribution URL/SHA256, container digest and virtual resources
are recorded in [period-fixed-vm.json](../environment/period-fixed-vm.json).
The Docker 28.0.4 archive is independently hash-checked on the host and guest.
Its existing PERIOD userland image and measurement drivers are unchanged.

Official source records used to establish the pins:

- [Canonical dated release](https://cloud-images.ubuntu.com/releases/noble/release-20261017/)
- [Canonical SHA256SUMS](https://cloud-images.ubuntu.com/releases/noble/release-20261017/SHA256SUMS)
- [Canonical package manifest](https://cloud-images.ubuntu.com/releases/noble/release-20261017/ubuntu-24.04-server-cloudimg-amd64.manifest)
- [Docker static binaries](https://download.docker.com/linux/static/stable/x86_64/)
- [Canonical NoCloud/QEMU instructions](https://docs.cloud-init.io/en/latest/howto/launch_qemu.html)

The provisioned VM uses the `pc-q35-8.2` machine, `qemu64` CPU model, two virtual
CPUs, 6,144 MiB RAM and a fresh 40 GiB sparse overlay. Each case has its own VM
on a separate disposable `ubuntu-24.04` Actions runner. Physical CPUs and host
QEMU package versions are recorded; they are not claimed identical. Hosted
nested virtualization availability is not guaranteed by GitHub, so missing KVM
is a retained setup failure, never a completed workload observation.

## Registered execution

The workflow first runs a separate `boot` job that boots the guest, installs the
pinned Docker binaries, pulls the existing immutable PERIOD image and confirms
that an actual container sees the fixed guest kernel. Only after this job passes
does the workflow run the five-case matrix.

| Item | Fixed value |
| --- | --- |
| Cases | reorder_3, reorder_4, account, lazy01, twostage |
| Methods | period and author_serialized_abi16 |
| Repetitions | Three paired repetitions per case; AB, BA, AB |
| Depth / schedule budget | 3 / 10,000 |
| Per-comparison outer limit | 240 seconds |
| Instrumentation and benchmarks | Rebuilt from the unchanged pinned source in the fixed VM |
| Additional diagnostic | Existing reorder_3 fixed witness, 20 pairs at scales 1.5 and 6.0 |
| Runtime networking | Disabled inside the privileged disposable measurement container |

This plans **30 comparison calls, 15 pairs, 40 diagnostic calls and five
benchmark builds**. Boot checks and setup commands are counted separately.
The commands are `bash scripts/period_fixed_vm.sh boot FRESH_OUTPUT` and
`bash scripts/period_fixed_vm.sh CASE FRESH_OUTPUT`. The output must be new.

## Preservation and acceptance

Each case retains `vm/` provisioning/boot/kernel evidence and `measurement/`
with the existing wrapper's unmodified measurement records. The workflow always
uploads available setup and failure logs. Disk images, overlays, Docker tarballs,
private SSH keys and built binaries are never included in artifacts or Git.

The archive step preserves exact bytes and flattens each case's `measurement/`
into the case root, keeping `vm/` beside it. A complete outer SHA256 manifest is
written before assessment. Existing `check_acceptance.assess` independently
recounts builds, logs, complete method pairs, timeouts and the diagnostic. The
VM-specific checker also requires the immutable download receipts, fixed guest
OS/kernel/package, unchanged kernel hash, actual container kernel, Docker engine
version and successful host/guest exit records for every case and the boot job.
Absent or invalid evidence fails acceptance; a shell exit code alone cannot pass.

The workflow permanently preserves every available outcome on the exact
triggering branch under `results/2026-11-30/fixed-vm-RUN-attemptN/`, with derived
receipts under `results/2026-11-30/summaries/fixed-vm-RUN-attemptN/`. The automated
commit records the owner's requested preservation and does not represent an
independent student contribution. Publication uses a normal push, preserves
other commits, and does not replace an existing batch. Acceptance is required
only after the evidence is retained, so failed attempts also remain inspectable.

The boot-only dispatch is a provisioning check and cannot establish five-case
acceptance. Full acceptance requires all 30 comparisons and 40 diagnostics to
complete under the registered limits. If a case fails, its evidence is retained.
A subsequent repair or timeout change requires an explicit new attempt or
protocol revision; no successful subset replaces the failed five-case batch.

No old timing means are overwritten or pooled with these VM measurements.
Passing this scope demonstrates a reproducible fixed-kernel build/run path,
not a guaranteed course score or recovery of missed weekly commits.
