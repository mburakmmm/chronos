# Nox capability matrix

Last updated 2026-12-11.
Chronos development after `1.0.0`.

This document separates documentation findings from executable verification. A documented API is not marked fully verified until an appropriate Chronos proof of concept compiles and runs.

## Toolchain snapshot

| Item | Observed value | Status |
|---|---|---|
| Compiler | `noxc 2.9.0` | current verification pin; historical release evidence below |
| Host | Darwin 27.2.0 arm64 | verified locally |
| LLVM driver | `/usr/bin/clang` | present; compile/run POC verified |
| C driver | `/usr/bin/cc` | present |
| QBE | `~/.nox-lang/bin/qbe` | present; compile/run POC verified |
| Project profile | hosted by default | hosted run and pure freestanding check verified |
| Git repository | local `main` branch | initialized after explicit sandbox approval |

## Package and module capabilities

| Capability | Evidence | Status |
|---|---|---|
| `nox.json` project discovery | Minimal projects fetched, checked, and ran with Nox 2.1.0 | verified |
| Local Git package dependency | Two local packages fetched and pinned by exact commit | verified |
| Dependency alias import | Root `cron.nox` imported as `chronos.cron` | verified |
| Nested source namespace | `chronos/cron.nox` required `chronos.chronos.cron` | verified; rejected for Chronos layout |
| `nox.lock` reproducible pin | Local package refs resolved to exact commits | verified in POC |
| Fetched Chronos package | Standalone consumers use canonical and custom aliases; locked Nyx/Aether use `chronos` | verified on LLVM/QBE with Nox 2.9.0 |

## Time capabilities

| API or behavior | Documentation finding | Executable status |
|---|---|---|
| `nox.time.now_ms()` | Unix epoch milliseconds from wall clock; may jump | callable on LLVM/QBE; monotonicity is intentionally not claimed |
| `nox.time.now()` | Current UTC `DateTime` | verified on LLVM/QBE |
| `nox.time.from_epoch_ms(ms)` | Pure UTC conversion | fixed-input probe verified |
| `DateTime.to_epoch_ms()` | UTC calendar to epoch milliseconds | fixed-input round-trip verified |
| `nox.time.instant_now()` | Monotonic interval clock | verified on LLVM/QBE |
| `Instant.elapsed_ms()` | Monotonic elapsed milliseconds | verified on LLVM/QBE |
| `nox.time.boot_ms()` | Monotonic counter including device suspend | difference measurement verified on LLVM/QBE; physical suspend not emulated |
| `nox.time.sleep_ms(ms)` | Outside a task it blocks the thread; inside an async task Nox 2.1.98 suspends only that fiber | latest two-task probe verified on LLVM/QBE |
| Time zones | `nox.time` calendar conversion is UTC | opt-in Chronos rules derived from IANA tables and verified with Nox 2.2.70 LLVM/QBE |
| Clock capability | Clock-reading APIs unavailable in freestanding profile | pure calendar accepted and clock APIs rejected with `CapabilityNotGranted` |

The documented suspend behavior of `Instant` differs by platform, while `boot_ms()` includes suspend time on documented platforms. Chronos delay semantics will be fixed only after the clock POCs and design decision are complete.

## Concurrency capabilities

| Capability | Documentation finding | Executable status |
|---|---|---|
| `async def`, `spawn`, `Task[T]`, `await` | Supported | verified on LLVM/QBE |
| Task exception propagation | `await` re-raises task failures | verified on LLVM/QBE |
| `Task.cancel()` | Cooperative; observed at an `await` point | verified on LLVM/QBE |
| `Channel[T]` | Typed bounded/rendezvous channel | bounded channel verified on LLVM/QBE |
| `Channel.wait(ms)` | Cooperative bounded timeout/wake | background-command proof verified on LLVM/QBE |
| `spawn` with command and reply channels | [Scheduler ownership proof](../proofs/background_scheduler_ownership.nox) creates the scheduler, clock and callbacks in the task and joins after stop acknowledgement | Verified locally on macOS arm64, LLVM/QBE, with Nox 2.2.126 and 2.2.174 |
| Command wake and timeout | [Worker wake proof](../proofs/background_scheduler_wake.nox) recalculates after add/remove and ticks after the real wait expires. A separate probe verifies `Channel.wait(0)` readiness | Wake proof verified locally with 2.2.126 and 2.2.174; zero-timeout probe verified with 2.2.126, both on macOS arm64 and LLVM/QBE |
| Shutdown while a synchronous handler is active | [Worker lifecycle proof](../proofs/background_scheduler_lifecycle.nox) uses separate stop and command channels, `Task.wait(ms)` for a bounded observation, and an atomic flag in the fixture to confirm callback entry | Verified locally on macOS arm64, LLVM/QBE, with Nox 2.2.126 and 2.2.174 |
| Background package contract with one task-pool worker | Factory captures, command admission, late reply, callback outcome and join | `NOX_POOL_WORKERS=1` passes on Nox 2.9.0 with LLVM/QBE on macOS arm64. |
| LLVM scheduler | Multi-core M:N work-stealing | two-worker sleep probe allowed fast task to progress |
| QBE scheduler | M:N work-stealing in hosted Nox since 2.1.111 | task-local sleep and channel wake allow peer tasks to progress |
| Class-valued channel messages | `Channel[BackgroundCommand]` command transport | verified on LLVM/QBE with Nox 2.1.98 |
| Direct class spawn arguments | Historical 2.1.0 QBE proof rejected the form | not used by Chronos; current command POC uses channels |
| Execution interruption | Pure computation is not stopped by cooperative task cancellation | verified limitation; no timeout claim |
| `nox.tasks.with_timeout` | Applies a wait budget and requests cooperative cancellation on expiry | Nox 2.9.0 returned a completed result and raised `TaskTimeoutError` for a task awaiting an empty channel. Awaiting the pending task then raised `CancelledError` on LLVM/QBE. |
| `nox.tasks.set_pool_workers` and `nox.atomic.Event` | Application-controlled pool capacity and process-local signal with a generation counter | Nox 2.9.0 reported two configured workers on LLVM/QBE. A spawned task pulsed and set an event through its handle, and the caller observed the generation and flag, waited for the task and freed the event. |

## Language model capabilities

| Capability | Evidence | Status |
|---|---|---|
| Typed handler fields | Function value stored and invoked from `Job` | verified on LLVM/QBE |
| Closures | Captured adder stored in job list/dictionary | verified on LLVM/QBE |
| Indexed class values and keyed class-list sorting | `dict[str, Entry]`, deletion, membership, and `list[Entry].sort(key=...)` | verified on LLVM/QBE with Nox 2.1.111 |
| Optional values | `Job | None` narrowing | verified on LLVM/QBE |
| Custom errors | `HandlerError(Exception)` raised and caught | verified on LLVM/QBE |
| Structural protocol values | Heterogeneous `list[Trigger]` dispatch | verified on LLVM/QBE |
| Generic inference | Generic identity function inferred from argument | verified on LLVM/QBE |
| Explicit generic call syntax | `identity[str](...)` | rejected by installed 2.1.0 despite current documentation; avoid until resolved |
| Deferred handler mutations | Context collected add/remove requests | verified as language/design POC |
| Module visibility | Opt-in `__all__` enforces a module export list | private import rejection verified for `handler_registry` and `persistent_scheduler` on LLVM/QBE with Nox 2.9.0 |
| Background worker language support | Direct callable spawn arguments, optional callable narrowing, protocol exports, runtime-name methods and returning literal loops | [Combined proof](../proofs/limitations/background_language_fixes.nox) and [private protocol rejection](../proofs/limitations/private_protocol_import.nox) on Nox 2.9.0, LLVM/QBE |

## Test and filesystem capabilities

| Capability | Documentation finding | Executable status |
|---|---|---|
| `noxc test` | Finds and runs `*_test.nox` programs | verified; 21 test programs passed |
| `nox.test` assertions | Typed assertion helpers and `TestSuite` | typed assertion helpers verified; `TestSuite` pending |
| `nox.fs` | Hosted filesystem API; synchronous operations | `exists`/`remove_file` verified by the SQLite proof on LLVM/QBE |
| `nox.json` | JSON tree and writer APIs; numeric values are floats | deferred until serialization need |
| `nox.sqlite` | File-backed open/reopen, prepared statements, rows, explicit SQL transactions | verified with Nox 2.1.111 on LLVM/QBE; adapter and crash semantics pending |

## Evidence log

### P6-TZ-001 — generated IANA provider and durable zoned cursor

The provider generator compiles checksum-pinned IANA 2026f data with tzcode 2022g and checks offsets against Python `zoneinfo` from the compiled files. It reproduced the checked-in tables byte-for-byte. Nox 2.2.70 LLVM/QBE verified explicit named-zone lookup, a 2030 Berlin fold, Istanbul's UTC mapping and an optional `ZoneProvider` protocol in `PersistentScheduler`. The Nox scheduler and provider use no host timezone, filesystem or network calls. SQLite is the optional hosted adapter.

The SQLite verifier interrupted the process on both sides of cursor commit and after a callback effect. It also reopens an exhausted record, rejects an earlier resume cutoff and advances the record with a wider provider for the same ruleset. Reproduce with `python3 scripts/verify_persistence.py`. [Provider and delivery contract](timezone-design.md)

### P0-PKG-001 — dependency namespace layout

Date: 2026-11-09/10  
Compiler: Nox 2.1.0  
Host: macOS arm64

Results:

```text
root package + import chronos.cron              -> exit 0, root-module
nested package + import chronos.cron            -> exit 1, module not found
nested package + import chronos.chronos.cron    -> exit 0, nested-module
```

Decision: public modules live at package root.

### P0-CAL-001 — pure epoch/calendar round trip

Source: `examples/calendar_probe.nox`  
Expected fixed timestamp: `2024-01-01 00:00:00` and `True`

Results:

```text
noxc check examples/calendar_probe.nox                         -> exit 0
noxc check --profile freestanding examples/calendar_probe.nox  -> exit 0
noxc run --backend llvm examples/calendar_probe.nox            -> exit 0, expected output
noxc run --backend qbe examples/calendar_probe.nox             -> exit 0, expected output
noxc build --backend llvm ...                                  -> exit 0; binary ran successfully
noxc build --backend qbe ...                                   -> exit 0; binary ran successfully
noxc test tests                                                -> 1 passed, 0 failed
```

Observed output from both backend binaries:

```text
2024-01-01 00:00:00
True
```

### P0-TOOL-001 — project command flow

The Phase 0 project has exercised `noxc fmt`, `check`, `test`, `build`, `run`, and `fetch`. With an empty `requires` list, `fetch` reported no dependencies and did not create `nox.lock`.

### P4-LANG-001 — module visibility

Sources: `proofs/limitations/module_visibility_source.nox` and `proofs/limitations/module_visibility_consumer.nox`.

Nox 2.1.186 `docs/language/modules.md` states that every top-level name is importable, there are no `public`/`private` keywords, and leading underscores do not hide names. The consumer proof imported a leading-underscore class and function and printed `7` then `9` on LLVM and QBE with both the pinned Nox 2.1.111 baseline and local Nox 2.1.186. Chronos therefore enforces its supported surface by a documented allowlist and compatibility policy rather than claiming compiler-enforced privacy.

### P0-TIME-001 — hosted clock APIs

Sources: `proofs/time_capabilities.nox`, `proofs/datetime_validation.nox`, and `proofs/int_overflow.nox`.

Both LLVM and QBE runs completed successfully. The clock probe observed nondecreasing values around a short sleep and exercised `now`, `now_ms`, `boot_ms`, `Instant.elapsed_ms`, and `Duration.as_ms`.

The freestanding check rejected every clock-reading/sleeping call with `CapabilityNotGranted`, while the pure calendar probe type-checked in the same profile.

The invalid-date proof established that Nox 2.1.0 `DateTime` construction does not validate calendar fields. Chronos must validate them before conversion. The integer proof established signed 64-bit wrapping behavior for plain `int`, so Chronos timestamp arithmetic requires explicit overflow checks.

A later pre-epoch proof using `DateTime(1969, 12, 27, ...).to_epoch_ms()` did not complete on the installed toolchain. Chronos therefore rejects negative epoch milliseconds and supports UTC timestamps from Unix epoch `0` forward. This is a reduced, explicit compatibility boundary rather than an unverified historical-date claim.

### P0-HANDLER-001 — handler and trigger representation

Source: `proofs/handler_model.nox`.

The same source ran successfully on LLVM and QBE and produced identical output. It verified typed handler fields, captured closures, job lists/dictionaries, optional narrowing, a custom handler exception, heterogeneous protocol values, inferred generics, and deferred add/remove requests.

An explicit generic call written as `identity[str]("ok")` failed on the installed Nox 2.1.0 with `unknown generic constructor: identity`, although current documentation describes that syntax. Inferred invocation (`identity("ok")`) succeeded on both backends. Chronos will use only the verified form unless the compiler behavior is resolved.

### P0-CONC-001 — tasks, channels, cancellation, and blocking sleep

Sources: `proofs/concurrency_model.nox`, `proofs/scheduler_sleep_probe.nox`, `proofs/qbe_class_spawn_rejection.nox`, and `proofs/background_command_model.nox`.

The portable concurrency proof produced identical output on LLVM and QBE. Task failures crossed `await`, cancellation surfaced at an awaited operation, and a cancelled task containing no `await` completed normally. This confirms that task cancellation cannot enforce a callback timeout.

The original Nox 2.1.0 run printed `fast sleeper` on LLVM and `sleeper fast` on QBE. The same source on Nox 2.1.98 printed `fast sleeper` on both backends. Current Nox documentation and runtime source define task-local `sleep_ms` as fiber suspension on both backends, so the old ordering result is not treated as a robust whole-scheduler blocking proof.

A spawned task with a class argument ran on LLVM and was rejected by QBE under the original 2.1.0 audit. Chronos does not depend on that boundary. On 2.1.98, `proofs/background_command_model.nox` transported class-valued commands through a typed channel, used `Channel.wait(1000)` for cooperative wake, shut down the owned worker, and printed `7` on LLVM and QBE.

This POC verifies wait/wake and command transport primitives only. Chronos background mode remains deferred until one worker can own the full scheduler/job state, provide bounded command responses, recompute earlier deadlines, and expose observable bounded lifecycle handling.

## Minimum Nox version

The current development and CI baseline is Nox 2.9.0. Historical implementation evidence began on 2.1.0. See the [limitations audit](../NOX_LIMITATIONS.md) for version-specific results and the [compatibility matrix](compatibility.md) for current coverage.

## Phase 1 implementation evidence

The typed time and clock slice was verified with:

```text
noxc test tests                                      -> 3 passed, 0 failed
noxc run --backend llvm tests/time_test.nox          -> exit 0
noxc run --backend qbe tests/time_test.nox           -> exit 0
noxc run --backend llvm tests/clock_test.nox         -> exit 0
noxc run --backend qbe tests/clock_test.nox          -> exit 0
noxc check --profile freestanding time.nox           -> exit 0
noxc check --profile freestanding clock.nox          -> exit 0
noxc check --profile freestanding system_clock.nox   -> expected CapabilityNotGranted
noxc run --backend llvm examples/clock.nox           -> exit 0
noxc run --backend qbe examples/clock.nox            -> exit 0
```

The pure time/FakeClock modules remain freestanding-compatible. The production adapter is isolated in `system_clock.nox` so its required `clock` capability does not leak into pure trigger tests.

The pure trigger slice was verified with:

```text
noxc test tests                                       -> 5 passed, 0 failed
noxc run --backend llvm tests/trigger_test.nox        -> exit 0
noxc run --backend qbe tests/trigger_test.nox         -> exit 0
noxc run --backend llvm tests/interval_test.nox       -> exit 0
noxc run --backend qbe tests/interval_test.nox        -> exit 0
noxc run --backend llvm examples/triggers.nox         -> exit 0
noxc run --backend qbe examples/triggers.nox          -> exit 0
noxc check --profile freestanding trigger.nox         -> exit 0
```

UTC one-shot values and monotonic interval values are separated by type and protocol. A 100-step deterministic recurrence test confirms strictly increasing fixed-rate results.

The UTC cron slice was verified with:

```text
noxc test tests                                      -> 7 passed, 0 failed
noxc run --backend llvm tests/cron_test.nox          -> exit 0
noxc run --backend qbe tests/cron_test.nox           -> exit 0
noxc run --backend llvm examples/cron_utc.nox        -> exit 0
noxc run --backend qbe examples/cron_utc.nox         -> exit 0
noxc check --profile freestanding cron.nox           -> exit 0
```

Golden tests cover lists, ranges, steps, malformed tokens, expression bounds, minute/hour/day/month/weekday transitions, DOM/DOW combinations, leap day, month length, year rollover, unsatisfiable schedules, overflow, and 50 successive increasing results.

## Phase 2 job/registry evidence

The initial job and registry slice was verified with typed handlers, captured closures, structural UTC/monotonic trigger fields, subclass dispatch, bounded class-valued lists, lexical string comparison, list insertion/removal, and custom job errors on both LLVM and QBE.

The first production-shaped model used `int | None` class fields for scheduled and completion timestamps. It passed `noxc check` but reached the installed Nox 2.1.0 generic unsupported-codegen path with the full job model. Nox 2.2.126 executes the actual production job model with an optional completion field on LLVM and QBE. The scheduler keeps a separate internal due-index representation.

```text
noxc test tests                                      -> 9 passed, 0 failed
noxc run --backend llvm tests/job_test.nox          -> exit 0
noxc run --backend qbe tests/job_test.nox           -> exit 0
noxc run --backend llvm tests/registry_test.nox     -> exit 0
noxc run --backend qbe tests/registry_test.nox      -> exit 0
noxc run --backend llvm examples/registry.nox       -> exit 0
noxc run --backend qbe examples/registry.nox        -> exit 0
noxc check --profile freestanding job.nox           -> exit 0
noxc check --profile freestanding registry.nox      -> exit 0
```

## Phase 2 UTC manual-scheduler evidence

The first manual scheduler slice verifies injected clocks, inclusive registration boundaries, forward/backward UTC clock jumps, strictly-exclusive recurrence, explicit lifecycle, deterministic due ordering, completed one-shot retention, parsed cron attachment, inline exception containment, reentrant add/remove, stale generation rejection, active ID reuse protection, stop-during-callback behavior, and a bounded 100-jobs-due-at-once case.

A helper that accepted `list[DueItem]` and called `items.insert(...)` passed type checking but reached Nox 2.1.0's unsupported codegen path. Moving insertion into `_collect_due`, where the list is a local owned value rather than a function parameter, compiled and ran on LLVM and QBE. Chronos does not mutate list parameters in this scheduler path.

```text
noxc test tests                                      -> 11 passed, 0 failed
noxc run --backend llvm tests/executor_test.nox     -> exit 0
noxc run --backend qbe tests/executor_test.nox      -> exit 0
noxc run --backend llvm tests/scheduler_test.nox    -> exit 0
noxc run --backend qbe tests/scheduler_test.nox     -> exit 0
noxc run --backend llvm examples/poll.nox           -> exit 0
noxc run --backend qbe examples/poll.nox            -> exit 0
noxc check --profile freestanding executor.nox      -> exit 0
noxc check --profile freestanding scheduler.nox     -> exit 0
```

The monotonic integration extends the same scheduler with elapsed delay, fixed-rate, and fixed-delay coverage. Tests verify that UTC wall jumps do not change monotonic eligibility, fixed-rate anchors do not drift when handlers advance the fake clock, and fixed-delay recurrence uses actual monotonic completion after success or failure. Mixed snapshots use an explicit UTC-before-monotonic domain order rather than comparing unrelated integer clocks.

```text
noxc run --backend llvm tests/job_test.nox          -> exit 0
noxc run --backend qbe tests/job_test.nox           -> exit 0
noxc run --backend llvm tests/scheduler_test.nox    -> exit 0
noxc run --backend qbe tests/scheduler_test.nox     -> exit 0
noxc run --backend llvm examples/once.nox           -> exit 0
noxc run --backend qbe examples/once.nox            -> exit 0
noxc run --backend llvm examples/every.nox          -> exit 0
noxc run --backend qbe examples/every.nox           -> exit 0
noxc run --backend llvm examples/cancel.nox         -> exit 0
noxc run --backend qbe examples/cancel.nox          -> exit 0
noxc check --profile freestanding job.nox           -> exit 0
noxc check --profile freestanding scheduler.nox     -> exit 0
```

## Phase 2 lifecycle-event evidence

The lifecycle slice verifies closure-valued listener lists on LLVM and QBE, a configurable 0–64 listener bound, synchronous registration-order delivery, per-listener exception containment, saturating failure counting, and rejection of scheduler mutation during event delivery. The scheduler retains no event queue/history. Deterministic fake-clock tests distinguish planned time from actual UTC observations and derive success/failure duration from monotonic observations. A handler exception containing a secret marker is exposed only as `handler-error`.

```text
noxc test tests                                      -> 13 passed, 0 failed
noxc run --backend llvm tests/events_test.nox       -> exit 0
noxc run --backend qbe tests/events_test.nox        -> exit 0
noxc run --backend llvm tests/scheduler_events_test.nox -> exit 0
noxc run --backend qbe tests/scheduler_events_test.nox  -> exit 0
noxc run --backend llvm examples/events.nox         -> exit 0
noxc run --backend qbe examples/events.nox          -> exit 0
noxc check --profile freestanding events.nox        -> exit 0
noxc check --profile freestanding scheduler.nox     -> exit 0
```

## Phase 3 pure-policy evidence

The first Phase 3 slice verifies bounded misfire decisions, inclusive millisecond grace, separate catch-up dispatch/evaluation caps, forbid/queue-one overlap configuration, rejection of concurrent allow mode, total-attempt retry semantics, and overflow-safe capped exponential delay. The module is pure and does not yet alter scheduler dispatch.

```text
noxc test tests                                      -> 14 passed, 0 failed
noxc run --backend llvm tests/policy_test.nox       -> exit 0
noxc run --backend qbe tests/policy_test.nox        -> exit 0
noxc run --backend llvm examples/policies.nox       -> exit 0
noxc run --backend qbe examples/policies.nox        -> exit 0
noxc check --profile freestanding policy.nox        -> exit 0
```

## Phase 3 job-policy and misfire evidence

Jobs defensively copy `JobPolicies`; legacy factories install fire-once/max-grace, forbid, and no-retry defaults, while explicit policy-aware factories accept custom bundles. Scheduler tests verify exact-boundary dispatch, skip, fire-once inside/outside grace, day-long forward jumps, fixed-rate anchor preservation, unsupported-policy atomic rejection, misfired/skipped events, and a per-item wall-clock recheck after a callback moves UTC backward.

Attempting to add a trailing optional `JobPolicies | None = None` argument to the exported job factories exposed a new cross-module default-argument `TypeMismatch` despite `job.nox` itself passing type checking. Chronos retained the existing factory signatures and added explicit `_with_policies` variants. This and earlier Nox issues are tracked in `NOX_LIMITATIONS.md`.

```text
noxc test tests                                      -> 15 passed, 0 failed
noxc run --backend llvm tests/job_test.nox          -> exit 0
noxc run --backend qbe tests/job_test.nox           -> exit 0
noxc run --backend llvm tests/scheduler_policy_test.nox -> exit 0
noxc run --backend qbe tests/scheduler_policy_test.nox  -> exit 0
noxc run --backend llvm examples/misfire.nox        -> exit 0
noxc run --backend qbe examples/misfire.nox         -> exit 0
noxc check --profile freestanding job.nox           -> exit 0
noxc check --profile freestanding scheduler.nox     -> exit 0
```

## Phase 3 bounded catch-up evidence

Catch-up tests enumerate fixed-rate and UTC cron occurrences from their original anchors, dispatch no more than the configured count, bound evaluation separately, and jump directly to the first future occurrence. Exact coalesced counts and truncated lower bounds are distinguished in events and tick results. Removing a job during the first catch-up callback invalidates remaining snapshot work.

```text
noxc test tests                                      -> 15 passed, 0 failed
noxc run --backend llvm tests/scheduler_policy_test.nox -> exit 0
noxc run --backend qbe tests/scheduler_policy_test.nox  -> exit 0
noxc run --backend llvm examples/catch_up.nox       -> exit 0
noxc run --backend qbe examples/catch_up.nox        -> exit 0
noxc check --profile freestanding scheduler.nox     -> exit 0
```

## Phase 3 bounded overlap evidence

Queue-one tests verify that a same-thread nested tick retains only the earliest next fixed-rate occurrence, discards a later observed overlap, and never recursively starts an unrelated job. Forbid drops the observed fixed-rate and UTC-cron occurrence without incrementing execution count. Completion-anchored fixed-delay produces no synthetic pre-completion occurrence. Removing the active job drops its queued slot and reports the queued planned time in the cancellation event. All overlap state is per job and finite; no concurrent executor or cross-thread safety is claimed.

```text
noxc test tests                                      -> 16 passed, 0 failed
noxc run --backend llvm tests/scheduler_overlap_test.nox -> exit 0
noxc run --backend qbe tests/scheduler_overlap_test.nox  -> exit 0
noxc run --backend llvm examples/queue_one.nox      -> exit 0
noxc run --backend qbe examples/queue_one.nox       -> exit 0
noxc check --profile freestanding events.nox        -> exit 0
noxc check --profile freestanding scheduler.nox     -> exit 0
```

## Phase 3 bounded fixed-retry evidence

Fixed retry tests verify monotonic delay deadlines, attempts one through the configured total cap, original occurrence identity across attempts, late single dispatch, success, exhaustion, removal, and explicit deadline-overflow failure. Regular recurrence is suspended during retry and resumes from the unchanged fixed-rate anchor or terminal fixed-delay completion. Catch-up-plus-retry and queue-one-plus-retry configurations fail atomically. Execution and retry events expose bounded attempt/deadline data without raw exception payloads.

```text
noxc test tests                                      -> 17 passed, 0 failed
noxc run --backend llvm tests/scheduler_retry_test.nox -> exit 0
noxc run --backend qbe tests/scheduler_retry_test.nox  -> exit 0
noxc run --backend llvm examples/retry.nox          -> exit 0
noxc run --backend qbe examples/retry.nox           -> exit 0
noxc check --profile freestanding events.nox        -> exit 0
noxc check --profile freestanding scheduler.nox     -> exit 0
```

## Phase 3 bounded exponential-retry evidence

Exponential scheduler tests verify base delay, doubling, maximum-delay saturation across repeated attempts, terminal success, and a separate exhaustion chain. The scheduler reuses the same single monotonic deadline state as fixed retry; it adds no retry collection or background waiter. Catch-up and queue-one combinations remain atomically rejected for both retry modes.

```text
noxc test tests                                      -> 17 passed, 0 failed
noxc run --backend llvm tests/scheduler_retry_test.nox -> exit 0
noxc run --backend qbe tests/scheduler_retry_test.nox  -> exit 0
noxc run --backend llvm examples/exponential_retry.nox -> exit 0
noxc run --backend qbe examples/exponential_retry.nox  -> exit 0
noxc check --profile freestanding scheduler.nox     -> exit 0
```

## Phase 3 deterministic shutdown evidence

The shutdown matrix verifies stop-before-start, idempotent terminal events, restart/tick rejection, pending-retry suppression, queued-overlap suppression, and invalidation of the remaining bounded catch-up snapshot after a handler requests stop. An active inline handler returns and records its outcome; no later callback starts. The test contains no real sleep or background task and completed on both backends without a hang.

```text
noxc version                                         -> noxc 2.1.98
noxc test tests                                      -> 18 passed, 0 failed
noxc run --backend llvm tests/scheduler_shutdown_test.nox -> exit 0
noxc run --backend qbe tests/scheduler_shutdown_test.nox  -> exit 0
noxc run --backend llvm proofs/background_command_model.nox -> exit 0, 7
noxc run --backend qbe proofs/background_command_model.nox  -> exit 0, 7
```

Manual mode therefore has a complete drain-current shutdown contract without claiming interruption, timeout enforcement, or a production background scheduler. Cooperative non-interruption of pure work is tracked as NXL-006.

## Phase 4 compatibility baseline

The Phase 4 Nox 2.1.111 matrix ran all 20 deterministic test programs and all 16 executable examples on both LLVM and QBE. The API contract test imported every allowlisted public name and verified the observable checkout-local API surface on both backends. Eleven clock-independent library modules type-checked in the freestanding profile. `system_clock.nox` passed hosted checking and produced the expected `CapabilityNotGranted` errors for `now_ms()` and `boot_ms()` under freestanding.

The retention regression executes one fixed-rate job 1,000 times with alternating handler failure/success. LLVM and QBE both preserve one registry entry, one schedule entry, one listener, 16 defensively copied metadata entries, a scalar execution count, and only the latest safe outcome/error summary. Its listener observes 3,004 synchronous events without storing them; Chronos owns no event or execution-history collection.

This is a reachable-state cardinality regression, not a process-RSS or allocator-reclamation measurement. It proves that Chronos exposes no growing retained collection along this execution path; it does not make a claim about backend garbage-collection timing or allocator behavior.

The scheduler sleep probe printed `fast sleeper`, the bounded command-channel proof printed `7`, and the cancellation proof ended with `49995000` on both backends. The exact development platform and unsupported platform rows are recorded in `docs/compatibility.md`.

[GitHub Actions run 43460710827](https://github.com/mburakmmm/chronos/actions/runs/43460710827) repeated that full matrix successfully on Linux x64, Linux arm64, macOS arm64, and Windows x64 for commit `a8211b0`. This is execution evidence only for those runner architectures and Nox 2.1.111; it does not imply support for untested platforms or Nox versions.

### P4-INT-001 — optional Nyx/Aether composition

Date: 2026-11-16
Compiler: Nox 2.1.186
Sources: `integrations/nyx/main.nox`, `integrations/aether/main.nox`, `scripts/verify_integrations.py`

Nyx `v0.29.0` resolved to `8acc737cadf58e5f7529e91e3838c095bce3c8ad`; Aether `v0.12.0` resolved to `eef4664b5c7a2f9ec4c3bea19004f6bbebbdc001`. Both locked integrations completed LLVM and QBE code generation and execution locally. The separate Linux x64 CI job repeats the same matrix with the checksum-pinned Nox 2.1.186 release archive.

A flat source overlay failed because the open NXL-003 alias-shadowing behavior confused framework locals named `errors` and `registry` with Chronos root module aliases. Placing the unchanged module bodies under the intended `chronos.*` namespace and mechanically qualifying only Chronos internal import statements eliminated the collisions. Because NXL-007 still blocks those imports in the Chronos root project itself, this is composition evidence rather than external package-install evidence.

### P5-SQLITE-001 — optional persistence primitives

Date: 2026-11-17

Compiler: checksum-pinned Nox 2.1.111

Host: macOS arm64

Sources: `proofs/persistence/sqlite_transaction_probe.nox`, `proofs/persistence/sqlite_store_integration.nox`, `sqlite_store.nox`, `scripts/verify_persistence.py`

The retained file-backed SQLite probe passed on LLVM and QBE. It created a schema, committed a prepared insert, started a second transaction, triggered a primary-key violation after another insert, explicitly rolled the transaction back, closed/reopened the file, and observed only the committed row. A SQL-shaped handler-key payload remained exact bound data and did not alter the schema.

The primitive proof establishes `nox.sqlite.open`, `Connection.execute` transaction statements, `Connection.prepare`, zero-based `Statement.bind_*`, `Statement.execute`, `Connection.query`, `Row` getters, close/reopen persistence, and constraint error handling. Nox exposes no high-level transaction object in this baseline, so adapter initialization owns an explicit rollback path.

The adapter integration passed on LLVM and QBE. It covers transactional schema initialization, persisted handler key/configuration, close/reopen load, atomic create/update/delete revision guards, stale conflicts, deterministic listing, malformed-row rejection, unsupported trigger/schema versions, closed-store behavior, and fixed backend-error redaction. A SQL-shaped configuration remains data.

This is definition-store evidence only: no migration, process-kill/power-loss simulation, handler hydration, scheduler restart recovery, concurrent scheduler, or durable-delivery claim exists yet.

The pure `store.nox` contract and its deterministic test also pass on LLVM/QBE and type-check freestanding. It contains no filesystem or database import, so persistence remains optional and the existing scheduler path remains dependency-free.

### P5-HANDLER-001 — binding stored configurations to trusted callbacks

Compiler: checksum-pinned Nox 2.1.111. Host: macOS arm64.

`tests/store_test.nox` and the optional SQLite verification exercise typed callback fields in dictionary-held objects, closures capturing a handler object and configuration string, and scheduler invocation on LLVM and QBE. The file-backed test confirms that a reopened definition raises `UnknownHandlerError` in a fresh empty registry. The minimal reproduction for direct list-parameter capture is tracked as `NXL-010`.

### P5-CODEC-001 — version 1 UTC definition restoration

The Nox 2.1.111 LLVM/QBE store tests verify exact signed-64-bit maximum values for UTC timestamps and policy durations, rejection of integer overflow and malformed configurations, and validation through the existing cron and policy constructors. The file-backed SQLite test verifies reconstructing a job from a committed record after reopening the database. The SQLite example dispatches the restored job through an explicitly driven scheduler.

### P5-ONCE-001 — committed consumption before one-shot dispatch

The Nox 2.1.111 LLVM/QBE subprocess suite verifies that `nox.os.exit` interrupts execution before the fixture's database close. A new process opens the same SQLite file after termination before the write, before commit, after commit and after a callback side effect. The verification script checks exit status, row revision, enabled state and an independent effect file. This covers single-owner process restart.

### P5-CRON-001 — persistent UTC cron cursor

The Nox 2.1.111 LLVM/QBE subprocess suite verifies rollback before commit, persistence after commit and no replay after a visible callback effect. Subsequent polls verify that a backward wall-clock reading leaves the committed cursor ahead of consumed times, and that the next on-time occurrence fires once. The suite also checks misfire skip and rejection of a nonmatching cursor.

### P5-SCHED-001 — manually driven persistent scheduler

The SQLite lifecycle proof verifies watch order, capacity, synchronous stop from a callback, recursive tick rejection, safe failure isolation and latest-outcome retention on Nox 2.1.111 LLVM/QBE. Closing and reopening the store preserves consumed one-shots and advanced cron cursors while a fresh scheduler starts with empty outcome slots.

### P5-MIGRATION-001 — SQLite v2 outcome migration

The Nox 2.1.111 LLVM/QBE migration proof opens a v1 fixture and injects a failure after DDL but before version commit. It verifies rollback of the new table, preservation of the old version and rows, and successful migration on retry. It also verifies fixed status validation, stale write rejection, bounded outcome retention and cascade deletion.

### P5-SECRET-001 — runtime credential reference

The optional SQLite verifier builds the hosted credential example on Nox 2.1.111 LLVM/QBE and runs it with a synthetic, missing and empty process environment value. It expects a fixed delivery status, reopens each fixture with SQLite to inspect its definition and outcome rows, and checks that the synthetic value is absent from the database file.
