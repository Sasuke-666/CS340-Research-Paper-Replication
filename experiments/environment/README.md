# PERIOD execution environment

`period-reference.json` records the immutable authors' source and image plus
the observed Ubuntu, Clang, GCC and Python versions in the 22 November account
acceptance case. The main compatible wrapper reads its source/image pins from
this profile and checks those tool versions inside the container before building.
Other tools and installed dependencies are fixed by the same image digest.
The original measurement drivers and experiment parameters are unchanged.

## Ordinary new-host run

Use the prerequisites and run commands in the root README. The default
`new-host` mode accepts another x86_64 Linux Docker host, records its actual
kernel and Docker versions, and validates the pinned container userland.
An optional read-only preflight can be saved separately:

```bash
ENV_CHECK=$(mktemp)
python3 scripts/check_period_environment.py > "$ENV_CHECK"
cat "$ENV_CHECK"
```

Exit zero and `"passed": true` mean that this environment preflight passed.
They do not establish successful instrumentation, benchmark execution or
scientific reproduction. A missing Docker daemon or incompatible host produces
exit 2 with the reasons in `problems`.

## Explicit reference-kernel check

The profile's reference kernel is `7.0.0-1017-azure`. To require an exact match
on the Docker daemon before downloading or starting a new batch, run:

```bash
python3 scripts/check_period_environment.py --strict-reference
PERIOD_ENVIRONMENT_MODE=strict-reference \
  bash scripts/period_container_compatible.sh account results/local-strict-001 3 240
```

This mode rejects a different kernel. It does not install or freeze the kernel
and does not provide a pinned VM image. Matching the kernel release also does
not establish identical CPU, VM, Docker engine or scheduler configuration.
Docker pins the userland image; its kernel belongs to the host. The historical
acceptance intentionally used separate hosts: its `reorder_4` case recorded
`7.0.0-1014-aws`, while the other cases recorded `7.0.0-1017-azure`. The recorded
new-host runs remain valid evidence within their stated environments.

## Files preserved by the main wrapper

The fresh evidence directory now contains:

- `environment_profile.json`: exact reference profile used by the wrapper.
- `host_environment.json`: client host, Docker daemon, tool observations,
  actual kernel and any preflight problems.
- `source_clone.txt`: source download/checkout output; cloning has a 420-second
  limit and a 15-second forced-stop grace period.
- `container_profile_check.json`: actual source, OS and compiler checks before
  instrumentation, if the container reached that step.
- `wrapper_status.json` and `wrapper_exit_code.txt`: last wrapper stage and
  actual exit status, including setup failures.

The existing image/build/measurement logs and container exit status remain in
the same directory when those stages are reached. A setup failure cannot be
treated as a zero-detection observation. Existing output directories are
rejected without changing their bytes. Wrapper status files are written after
the container exits, so a hosted batch's outer archive manifest covers them;
the case manifest continues to cover the files available inside the runner.

The course rubric asks for a pinned kernel as well as pinned userland tools.
This repository supplies an explicit kernel reference and an enforcing check,
but it does not yet supply a provisioned, fixed-kernel VM. That remaining
environment limitation must be retained in assessment claims.
