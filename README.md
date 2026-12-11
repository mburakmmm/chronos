<p align="center">
  <img src="docs/assets/chronos-banner.svg" alt="Chronos — deterministic scheduling for Nox" width="100%">
</p>

<p align="center">
  <a href="https://github.com/mburakmmm/chronos/actions/workflows/ci.yml"><img src="https://github.com/mburakmmm/chronos/actions/workflows/ci.yml/badge.svg" alt="Cross-platform CI"></a>
  <a href="https://github.com/mburakmmm/nox-lang/releases/tag/v2.9.0"><img src="https://img.shields.io/badge/Nox_dev-2.9.0-0e7490" alt="Development toolchain Nox 2.9.0"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-f59e0b" alt="MIT License"></a>
  <a href="https://github.com/mburakmmm/chronos/releases/tag/v1.0.0"><img src="https://img.shields.io/badge/Chronos-1.0.0-64748b" alt="Chronos 1.0.0"></a>
</p>

Chronos is a Nox-native library for deterministic UTC scheduling, monotonic timers, five-field cron expressions, and bounded in-process job execution. It is designed for scripts, CLIs, services, and application-owned workers without requiring a database, daemon, web framework, or cloud service.

> [!IMPORTANT]
> The [migration guide](docs/migration-guide.md) covers upgrades to Chronos 1.0.0 from the v0.5.0 source release.

Distributed workflows, operating-system cron replacement, and remote task queues are outside Chronos's scope.

## Why Chronos

- **Correct time domains** — UTC wall-clock deadlines and monotonic elapsed delays are represented separately.
- **Deterministic scheduling** — pure trigger calculations and fake-clock tests avoid timing-dependent unit tests.
- **Bounded policies** — catch-up, overlap, retries, listeners, retained state, and parser work all have explicit limits.
- **Portable execution** — the supported baseline is an application-owned manual scheduler with an inline executor.
- **Explicit guarantees** — UTC schedules, application-owned polling and experimental at-most-once dispatch for stored UTC one-shots and cron occurrences.

## Feature status

| Capability | Status | Notes |
|---|---|---|
| UTC one-shot scheduling | Implemented | Millisecond timestamps, explicit misfire handling |
| Monotonic delay and fixed-rate intervals | Implemented | Wall-clock jumps do not alter elapsed deadlines |
| Completion-anchored fixed-delay intervals | Implemented | Next run follows actual terminal completion |
| Five-field UTC cron | Implemented | Wildcards, lists, ranges, steps, bounded search |
| Manual in-process scheduler | Implemented | Explicit lifecycle, deterministic ordering, no hidden worker |
| Misfire and catch-up policies | Implemented | Skip, fire-once, and bounded catch-up |
| Overlap policies | Implemented | Forbid and one bounded pending occurrence |
| Retry policies | Implemented | None, fixed delay, and capped exponential backoff |
| Lifecycle events | Implemented | Synchronous bounded listeners with safe error categories |
| Public API contract | Frozen for 1.0 | The documented manual scheduler and core time, trigger, job, policy, and event APIs |
| Compiler-enforced API visibility | Opt-in | `handler_registry` and `persistent_scheduler` enforce their `__all__` export lists |
| Nyx/Aether integration examples | Verified separately | Request-driven manual polling; no core dependency or background claim |
| Nox package dependency consumption | Experimental | Git dependency with canonical or custom aliases on Nox 2.2.126 |
| Background scheduler | Experimental, unreleased | Hosted one-shot and delay worker in the development branch. [API and example](docs/api.md#chronosbackground--experimental-unreleased) |
| IANA zoned cron | Experimental | Optional version-pinned, application-generated rules for the single-owner persistent scheduler |
| SQLite definition store | Experimental | Single-owner, revision-checked adapter |
| Persistent scheduler | Experimental | Application-driven polling for watched UTC one-shot, UTC cron and opt-in IANA zoned cron definitions |
| Stored UTC one-shot dispatch | Experimental | At most one callback start per armed record through the single-owner SQLite path |
| Stored UTC cron dispatch | Experimental | Commit the next occurrence before invoking a callback through the single-owner SQLite path |
| Distributed coordination | Deferred | SQLite delivery runs under a single scheduler owner |

## Quick start

Install the archive for your platform from [Nox 2.2.126 releases](https://github.com/mburakmmm/nox-lang/releases/tag/v2.2.126), add its `bin` directory to `PATH` and verify the compiler version:

```sh
noxc version
```

Clone and verify the `v1.0.0` source release:

```sh
git clone --branch v1.0.0 https://github.com/mburakmmm/chronos.git
cd chronos
noxc test tests
noxc run examples/poll.nox
```

To consume Chronos 1.0.0 from another Nox project, add this entry to `requires` in its `nox.json` and run `noxc fetch`. Commit the resulting `nox.lock` to pin the resolved revision.

```json
{ "alias": "chronos", "repo": "github.com/mburakmmm/chronos", "ref": "v1.0.0" }
```

Use the dependency alias from your manifest in your imports. The published `v0.5.0` tag predates package-qualified imports. See the [migration guide](docs/migration-guide.md).

## UTC cron example

From a source checkout:

```nox
import nox.time
from chronos.cron import CronSchedule, parse
from chronos.time import UtcInstant

reference: UtcInstant = UtcInstant(
    nox.time.DateTime(2024, 1, 1, 8, 30, 0).to_epoch_ms()
)
weekdays: CronSchedule = parse("0 9 * * 1-5")
next_run: UtcInstant = weekdays.next_fire_after(reference)

print(nox.time.from_epoch_ms(next_run.as_epoch_ms()).to_str(), "UTC")
```

```text
2024-01-01 09:00:00 UTC
```

Runnable repository examples cover manual polling, one-shot jobs, intervals, UTC cron, cancellation, events, misfires, bounded catch-up, queue-one overlap, and fixed/exponential retries:

```sh
noxc run examples/once.nox
noxc run examples/every.nox
noxc run examples/fixed_delay.nox
noxc run examples/cron_utc.nox
noxc run examples/misfire.nox
noxc run examples/catch_up.nox
noxc run examples/queue_one.nox
noxc run examples/retry.nox
noxc run examples/exponential_retry.nox
```

## Execution model

Chronos separates scheduling decisions from handler execution. Built-in triggers perform pure calculations. The application owns the scheduler:

1. Register jobs and start the scheduler.
2. Call `tick()` from the application's loop or worker.
3. Chronos evaluates a finite due snapshot and invokes trusted handlers inline.
4. Call `stop()` to enter terminal drain-current shutdown.

An active handler is allowed to return. Shutdown prevents later due, catch-up, retry, and queued-overlap callbacks from starting. A handler exception becomes a bounded `handler-error` outcome and the scheduler applies the job's configured retry policy. Raw exception messages are omitted from scheduler events. Background execution is deferred, and Nox task cancellation is cooperative.

## Time and policy defaults

- Core calendar and cron scheduling uses UTC. The optional persistent scheduler can resolve explicitly named IANA zones with an application-generated ruleset. For daylight-saving transitions, callers select how to handle repeated times. Nonexistent local times are skipped. [IANA provider and DST policies](docs/timezone-design.md)
- Cron uses `minute hour day-of-month month day-of-week` with Sunday `0`.
- Restricted day-of-month and day-of-week fields use traditional OR semantics.
- Recurring next-fire calculation is strictly after the reference.
- Default misfire behavior fires one late occurrence with maximum grace.
- Default overlap behavior forbids a second instance.
- Default retry behavior performs no retry.
- Jobs registered with the manual scheduler live in memory and are lost at process exit. The optional SQLite store persists definitions for explicit application-driven recovery.
- Side-effecting handlers should be idempotent; exactly-once execution is not provided.

## Verification

Pushes to `main`, pull requests, and manual runs use the following GitHub-hosted matrix.

| Runner | Architecture | Backends |
|---|---|---|
| Ubuntu | x64 | LLVM and QBE |
| Ubuntu | arm64 | LLVM and QBE |
| macOS | arm64 | LLVM and QBE |
| Windows | x64 | LLVM and QBE |

The development matrix runs 21 deterministic tests, 18 core examples, 21 runtime and capability proofs, 22 freestanding module checks and three benchmark source type-checks with checksum-pinned Nox 2.9.0 archives. See [compatibility](docs/compatibility.md) for evidence and [capabilities](docs/capabilities.md) for the Nox API proofs.

A separate Linux x64 CI job verifies Chronos as a Git dependency and runs the optional Nyx `v0.29.0` and Aether `v0.12.0` integrations on LLVM and QBE. See [framework integrations](docs/integrations.md).

An isolated Linux x64 job verifies SQLite definition storage and process restart for UTC one-shot, UTC cron and zoned cron delivery on LLVM and QBE. See [delivery guarantees](docs/persistence.md#persistent-scheduler-lifecycle).

Run the complete local matrix with:

```sh
python3 scripts/verify.py
```

## Documentation

| Topic | Document |
|---|---|
| Public API | [docs/api.md](docs/api.md) |
| Development migrations | [docs/migration-guide.md](docs/migration-guide.md) |
| Architecture decisions | [docs/architecture.md](docs/architecture.md) |
| Performance benchmarks | [docs/benchmarks.md](docs/benchmarks.md) |
| Time semantics | [docs/time-semantics.md](docs/time-semantics.md) |
| UTC cron grammar | [docs/cron.md](docs/cron.md) |
| IANA time zones | [docs/timezones.md](docs/timezones.md) |
| Scheduler lifecycle | [docs/scheduler.md](docs/scheduler.md) |
| Jobs and registry | [docs/jobs.md](docs/jobs.md) |
| Execution policies | [docs/policies.md](docs/policies.md) |
| Framework integrations | [docs/integrations.md](docs/integrations.md) |
| Concurrency boundary | [docs/concurrency.md](docs/concurrency.md) |
| Optional persistence | [docs/persistence.md](docs/persistence.md) |
| Security model | [docs/security.md](docs/security.md) |
| Platform compatibility | [docs/compatibility.md](docs/compatibility.md) |
| Nox limitations | [NOX_LIMITATIONS.md](NOX_LIMITATIONS.md) |
| Release roadmap and notes | [Roadmap](docs/roadmap.md) · [1.0 draft](docs/release-1.0.0.md) |

## Contributing and security

Read [CONTRIBUTING.md](CONTRIBUTING.md) before proposing a change. Bug reports and feature requests use structured GitHub issue forms; design questions belong in GitHub Discussions.

Jobs execute with the host process's authority. Only trusted application code should register handlers, listeners, clocks, or custom triggers. Never place secrets in cron expressions, job IDs, job names, metadata, event payloads, or serialized configuration. Report vulnerabilities through the process in [SECURITY.md](SECURITY.md).

## License

Chronos is released under the [MIT License](LICENSE).
