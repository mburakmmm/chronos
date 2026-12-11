# Compatibility

Status: development verification baseline. Published Chronos 1.0.0 evidence is recorded separately below.

Last verified locally: 2026-12-11

## Verified development target

| Component | Verified value | Evidence status |
|---|---|---|
| Nox compiler | `noxc 2.9.0` | verified locally and pinned in cross-platform CI |
| Host | macOS 27.2.1 (`Darwin 27.2.0`) arm64 | verified locally |
| LLVM backend | Apple clang 21.0.0, arm64 target | full test/example matrix passed |
| QBE backend | Nox-installed QBE toolchain | full test/example matrix passed |
| Default profile | hosted | core, scheduler, examples, and `SystemClock` verified |
| Freestanding profile | no clock capability | 22 clock-independent modules type-checked on LLVM and QBE |

The `v1.0.0` release commit `2e90c87` passed all six CI jobs on Nox 2.2.126, including the fetched SQLite/IANA contract. The Phase 5 source release used Nox 2.1.111. [1.0.0 release CI](https://github.com/mburakmmm/chronos/actions/runs/46946050875) · [Phase 5 CI](https://github.com/mburakmmm/chronos/actions/runs/45267286106)

Development commit `674f262` passed all six CI jobs with Nox 2.9.0. The core matrix ran 21 tests, 18 examples and 21 runtime proofs, checked 22 freestanding modules and type-checked three benchmarks on LLVM and QBE. The macOS arm64 local run matched those results. [Nox 2.9.0 integration CI](https://github.com/mburakmmm/chronos/actions/runs/48777359280)

## Backend matrix

| Verification | LLVM | QBE |
|---|---:|---:|
| Deterministic test programs | 21 passed | 21 passed |
| Public API contract | passed | passed |
| Executable examples | 18 passed | 18 passed |
| Shutdown regression | passed | passed |
| Task-local sleep probe | `fast sleeper` | `fast sleeper` |
| Class-valued command channel and bounded worker stop | output `7` | output `7` |
| Cooperative cancellation proof | output ends with `49995000` | output ends with `49995000` |
| Cross-module Internal-name import proof | output `7`, `9` | output `7`, `9` |
| Clock-independent freestanding modules | 22 checked | 22 checked |

Nox 2.9.0 uses the M:N task scheduler with LLVM and QBE on the hosted profile. See the [Nox backend documentation](https://github.com/mburakmmm/nox-lang/blob/v2.9.0/docs/tools/backends.md). The task-local sleep and bounded `Channel.wait(ms)` probes exercise cooperative suspension on both backends.

Cancellation remains cooperative: a task reaches cancellation at an await/checkpoint, but non-awaiting computation runs to completion. Chronos therefore does not claim forceful callback cancellation or enforceable in-process execution timeouts.

The unreleased experimental background worker uses the hosted profile. Commit `8816a39` passed the full CI matrix with Nox 2.2.126, including its example and the fetched-package contract under both aliases. Its API contract also passed on macOS arm64 with Nox 2.2.183 on LLVM and QBE. The stable `v1.0.0` tag uses the application-driven scheduler. [Background API](api.md#chronosbackground--experimental-unreleased) · [Worker CI](https://github.com/mburakmmm/chronos/actions/runs/47363566262/attempts/2)

## Profile matrix

The following modules type-check with `--profile freestanding` on LLVM and QBE:

- `clock.nox`
- `cron.nox`
- `errors.nox`
- `events.nox`
- `executor.nox`
- `handler_registry.nox`
- `job.nox`
- `job_codec.nox`
- `local_cron.nox`
- `persistent_scheduler.nox`
- `policy.nox`
- `registry.nox`
- `scheduler.nox`
- `store.nox`
- `stored_cron.nox`
- `stored_dispatch.nox`
- `stored_once.nox`
- `stored_zoned_cron.nox`
- `time.nox`
- `timezone.nox`
- `timezone_civil.nox`
- `trigger.nox`

`system_clock.nox` type-checks in the hosted profile. Its freestanding rejection is expected and explicit: `nox.time.now_ms()` and `nox.time.boot_ms()` require the unavailable `clock` capability. Pure scheduling calculation remains usable without that adapter.

## Optional framework integration matrix

Framework packages run in an isolated job with the same Nox pin as core.

| Integration | Framework pin | Compiler | Local macOS arm64 | CI Linux x64 |
|---|---|---|---|---|
| Nyx request polling | `v0.29.0` / `8acc737cadf58e5f7529e91e3838c095bce3c8ad` | Nox 2.9.0 | LLVM/QBE passed | isolated CI job configured |
| Aether request polling | `v0.12.0` / `eef4664b5c7a2f9ec4c3bea19004f6bbebbdc001` | Nox 2.9.0 | LLVM/QBE passed | isolated CI job configured |

The job fetches and locks Chronos alongside the framework packages. Standalone cron and scheduler consumers exercise both `chronos` and the custom alias `schedulelib`. See [integration verification](integrations.md).

## Optional SQLite adapter matrix

The data-only `store.nox` module is part of the pure cross-platform matrix and does not import a database driver. SQLite itself is checked separately so absence of a system SQLite library cannot turn persistence into a mandatory core dependency.

| Verification | Compiler | macOS arm64 | CI Linux x64 |
|---|---|---|---|
| File reopen, explicit commit/rollback, constraint recovery, prepared values | Nox 2.9.0 | LLVM/QBE passed | isolated CI job configured |
| `SQLiteJobStore` schema/create/load/update/delete/corruption/version integration | Nox 2.9.0 | LLVM/QBE passed | isolated CI job configured |
| Single-owner UTC one-shot process termination and reopen | Nox 2.9.0 | LLVM/QBE passed | isolated CI job configured |
| Single-owner UTC cron cursor process termination and reopen | Nox 2.9.0 | LLVM/QBE passed | isolated CI job configured |
| Persistent scheduler lifecycle, bounded outcomes and SQLite reopen | Nox 2.9.0 | LLVM/QBE passed | isolated CI job configured |
| SQLite v1-to-v2 outcome migration, rollback and retention | Nox 2.9.0 | LLVM/QBE passed | isolated CI job configured |
| Pinned zoned cron, process restart across a fold, and explicit coverage extension | Nox 2.9.0 | LLVM/QBE passed | isolated CI job configured |
| Fetched SQLite and IANA package contract | Nox 2.9.0 | canonical and custom aliases passed on LLVM/QBE | isolated CI job configured |

SQLite runtime evidence covers macOS arm64 and the isolated Linux x64 CI job. The suite covers rollback and retry of the v1-to-v2 migration. Power-loss recovery, concurrent schedulers and SQLite support on other targets require separate verification.

## Platform claims

| Platform | Status |
|---|---|
| Linux x64 | LLVM/QBE passed in Nox 2.9.0 CI |
| Linux arm64 | LLVM/QBE passed in Nox 2.9.0 CI |
| macOS arm64 | LLVM/QBE passed locally and in Nox 2.9.0 CI |
| Windows x64 | LLVM/QBE passed in Nox 2.9.0 CI |
| Other architectures | unverified; no support claim yet |
| Freestanding targets | pure/manual modules type-check; no hosted clock or runtime execution claim |

The development workflow uses checksum-pinned Nox 2.9.0 archives. The Windows job uses a pinned LLVM-MinGW Clang, matching the Nox 2.9.0 native toolchain. [Nox 2.9.0 release](https://github.com/mburakmmm/nox-lang/releases/tag/v2.9.0)

## Reproduction commands

Use a writable isolated Nox home when the environment restricts the default compiler cache location.

```sh
NOX_HOME=/tmp/chronos-nox-home noxc test tests

for source in tests/*_test.nox; do
  NOX_HOME=/tmp/chronos-nox-home noxc run --backend qbe "$source" || exit 1
done

for backend in llvm qbe; do
  for source in examples/*.nox; do
    NOX_HOME=/tmp/chronos-nox-home noxc run --backend "$backend" "$source" || exit 1
  done
done
```

Freestanding checks must exclude `system_clock.nox` or expect its documented `CapabilityNotGranted` result.

Run the optional SQLite primitive and adapter integration matrix separately:

```sh
NOX_HOME=/tmp/chronos-persistence-nox-home python3 scripts/verify_persistence.py
```

## Compatibility policy

- Public behavior is tied to tests and compiling examples, not compiler documentation alone.
- Backend-specific differences are documented instead of silently skipped.
- A platform is not listed as verified without execution evidence.
- New Nox versions require the full test/example matrix plus the retained capability and limitation reproducers.
- Open and resolved compiler/runtime findings are tracked separately in `NOX_LIMITATIONS.md`.
- The [Stable allowlist](api.md#stable-surface-for-10) defines the compatibility contract. Nox enforces module export lists where Chronos declares `__all__`.
