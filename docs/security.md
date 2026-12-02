# Security model

Status: Phase 6 passed independent architecture and security review after the SEC-006 remediation in `cfa03bb`.

## 1.0 release-candidate review

The candidate retains bounded, application-driven scheduling and the reviewed single-owner SQLite commit model. Its verification covers these release controls:

| Control | Executed evidence |
|---|---|
| Parser and search bounds | The cron suite covers input size, field limits, invalid characters, search exhaustion and timestamp overflow. The zoned regression covers invalid stored identifiers and cursors. |
| Resource limits | Retention, policy, overlap and retry tests cover bounded per-job state, per-tick catch-up budgets, and retry exhaustion. The provider generator tests the archive-size limit and verified snapshot. |
| Shutdown | Scheduler tests cover terminal stop with pending work, catch-up, retry and queued overlap. SQLite tests cover stop during callback execution and process exits at the dispatch boundary. |
| Credential and error boundaries | The hosted SQLite tests verify that synthetic runtime credentials stay out of persisted definitions and outcomes. The zoned test verifies fixed provider errors and that other jobs still run. |

Trusted callbacks and providers run with host privileges. See the [release limits](release-1.0.0.md#known-limits) and [platform matrix](compatibility.md) for deployment scope.

## Phase 6 IANA and persistence review

The review traced generator input, provider lookup, stored cursor validation, SQLite revision-checked writes, callback dispatch and coverage extension. Runtime tables come from an application-owned provider. Generated providers use explicitly selected zones and do not consult the host timezone, filesystem or network.

| Finding | Fix and evidence |
|---|---|
| SEC-003. The generator loaded an unlimited file and reopened its path after verifying the checksum. | Read at most 4 MiB plus one byte for overflow detection. Verify and extract the same byte snapshot. Regression tests cover oversized files, digest mismatch and replacement of the path after verification. |
| SEC-004. Validating a stored cursor could launch a forward cron search. An impossible cron expression could exhaust the search window and mask an invalid record as a schedule error. | Check only the stored instant against its offset segment, cron fields and fold policy. The SQLite regression checks invalid status, unchanged revisions and continued polling of later watches. |
| SEC-005. Stored zone names could contain empty or dot path components before reaching a provider. | Reject these components before provider lookup. A provider still owns its allowlist and any access to external data. |
| SEC-006. An exception from an injected timezone provider could escape the per-job fault boundary and stop later watches. | Convert exceptions from provider version and rules lookups into fixed `TimezoneError` messages. SQLite regressions check both calls, cursor preservation and successful dispatch of a later UTC watch. |

SQLite writes use bound parameters and a revision compare-and-swap. The single-owner scheduler commits cursor consumption before invoking the trusted handler. The restart tests cover exit before commit, after commit and after a handler effect. A committed occurrence can remain unstarted if the process exits between commit and invocation. The old and replacement providers must be trusted when an operator migrates or resumes a record.

The delivery regression also covers a missing handler. Pending and skipped polls do not resolve one. An eligible execution still requires a registered handler before the compare-and-swap and remains unconsumed if binding fails.

Run `python -B scripts/test_timezone_generator.py` and `python3 scripts/verify_persistence.py` with Nox 2.2.126. For coverage bounds and the recovery procedure, see [IANA zoned cron](timezone-design.md).

### Independent review result

The review candidate is Chronos `8e35e14` on Nox 2.2.126. All six CI jobs passed, including the four platform runners, the SQLite delivery tests and the Nyx/Aether integration job. [Candidate CI run](https://github.com/mburakmmm/chronos/actions/runs/46458866260)

The independent reviewer compared the candidate to `b9bbba6` and required changes for SEC-006. A separate LLVM/QBE fixture reproduced both raw exception propagation and the skipped subsequent watch on the candidate.

The same reviewer independently retested the remediation in `cfa03bb` and passed the Phase 6 gate. The freestanding persistence check, civil-time probe and stored zoned cron regression passed on Nox 2.2.126 LLVM and QBE. The original fixture now dispatches the later UTC watch and advances its stored revision to 2. Both failing provider methods leave the zoned cursor unchanged and expose only fixed status and error messages.

| Boundary | Evidence to review |
|---|---|
| IANA archive and provider | `scripts/generate_timezone_fixture.py` verifies and extracts one bounded archive snapshot. `scripts/test_timezone_generator.py` covers archive replacement and digest/size rejection. `proofs/timezone/resolve_probe.nox` checks gaps, folds and historical offsets. |
| Stored configuration and search | `stored_zoned_cron.nox` validates identifiers, the pinned version and the exact cursor before evaluating delivery. `local_cron.nox` bounds candidate search. The storage integration proof checks that malformed definitions leave revisions unchanged. |
| Delivery and authority | `stored_dispatch.nox` binds an eligible handler before consuming the occurrence and runs it only after the store commits. `proofs/persistence/restart_worker.nox` exercises interruption at the commit and callback boundaries. |
| Recovery and shutdown | `persistent_scheduler.nox` limits work to watched records and owns stop state. Integration tests cover stop during execution, missing handlers, clock rewind, and explicit resume when the ruleset's coverage is exhausted. |

The reviewed deployment assumptions are a trusted application-supplied provider and registry, one scheduler owner per store, and a SQLite connection in autocommit mode.

## Phase 4 review result

The review covered every core module and the optional framework adapters for parser/search complexity, secret leakage, callback authority, resource exhaustion, and arbitrary execution. The core imports no process, shell, filesystem, network, HTTP, serialization, or dynamic-code facility. Nyx/Aether examples attach bounded request-driven polling but expose no Chronos administration route.

| Area | Enforced boundary | Review result |
|---|---|---|
| Cron input | 256 bytes, ASCII, five fields, 128 items, fixed field expansion | Control characters rejected before tokenization; parser performs no I/O or evaluation |
| Cron search | Eight calendar years and 100,000 transitions per next-fire query | Explicit `CronSearchLimitError`; no unbounded minute scan |
| Error reflection | Structured field/token for callers; raw cron token omitted from the default exception message | Prevents default log reflection while retaining precise programmatic diagnostics |
| Scheduler work | At most 10,000 jobs, 1,024 catch-up candidates and 10,000 catch-up evaluations across one tick | Prevents per-job catch-up limits from multiplying into millions of one-tick candidates |
| Retained state | Bounded registry, metadata, listener count, latest-only outcome, one retry and one queued overlap per job | No result, exception, event, retry, or missed-run history |
| Callback authority | Trusted typed handlers/listeners and application-supplied clocks/triggers | Full host-process authority is explicit; no sandbox or forceful timeout claim |
| Arbitrary execution | No string evaluation, shell/process executor, remote endpoint, or executable deserialization | No core arbitrary-code path beyond trusted application-supplied Nox objects |

Two findings were remediated during the review. `SEC-001` removed user-controlled cron tokens from the base exception message and rejects newline, carriage-return, DEL, and other ASCII control characters with an empty diagnostic token. `SEC-002` added global per-tick catch-up dispatch/evaluation ceilings; earlier bounds applied independently to each job and could compose into excessive snapshot work.

## Trust boundary

Chronos runs inside the host process and has the same authority as that process. Only trusted application code may register handlers and listeners or supply custom clock/trigger implementations.

Cron expressions and serialized job configuration are data, never executable Nox or shell text.

The Phase 5 store contract and SQLite adapter contain a handler key. The application-owned registry resolves it against explicitly registered callbacks. Missing keys fail closed. The registry passes configuration as opaque data to the callback, and application code must validate it before use.

Job IDs and `CronParseError.token` are application-visible diagnostic data. They must not contain secrets. Printable cron tokens remain available only through explicit field access; the default exception message does not interpolate them. Job IDs remain present in lifecycle events and duplicate/missing-job errors because they are scheduling identities.

## Required controls

- Never evaluate user-provided strings as Nox code.
- Never pass a cron expression or job string to a shell or operating-system cron.
- Never auto-run jobs during module import.
- Keep scheduler lifecycle application-owned and explicit.
- Reject malformed or oversized cron expressions before expansion.
- Bound cron search, catch-up, retry, overlap queues, event buffers, history, and concurrent work.
- Do not include handler arguments, secrets, or arbitrary exception payloads in events/logs by default.
- Treat persisted job definitions as untrusted input.
- Keep database paths in trusted application configuration and bind every stored value through prepared statements.
- Reject unknown schema/definition/handler/trigger/policy versions instead of guessing a decoder.
- Do not serialize closures, function pointers, live handles, or connections.
- Do not expose a network listener, remote administration endpoint, or process executor from the core MVP.

## Handler execution

Handlers are trusted code and can perform any action available to the application. Chronos does not sandbox them.

A handler exception is caught at the executor boundary and converted to a bounded safe failure summary. Chronos must not claim it can interrupt pure computation: Nox task cancellation is cooperative and cannot enforce a general callback timeout. Shutdown prevents every later callback from starting but permits the active trusted inline handler to return normally; a non-returning handler can therefore prevent the owning application thread from making progress.

## Resource denial of service

The cron parser uses explicit expression/item/expansion bounds. Next-fire calculation has both a calendar horizon and an iteration cap. The registry and scheduler enforce explicit job and listener-count bounds; due snapshots and retained per-job outcome state are finite. Event delivery is synchronous and retains no queue or history. Events omit job name, metadata, handler arguments/results, and raw exception messages.

One tick admits at most one ordinary/retry candidate per job plus a global maximum of 1,024 catch-up candidates. Catch-up discovery performs at most 10,000 next-occurrence evaluations across all jobs in that tick. When the global budget is exhausted, later catch-up jobs remain due for a later application-driven tick; the scheduler does not silently convert them into ordinary dispatches. Selection is deterministic in schedule-registration order before the resulting candidate snapshot is sorted by domain, planned time, and job ID.

A deterministic 1,000-execution regression covers retention claims together: bounded defensive metadata, constant registry/schedule/listener cardinality, no event buffer, a scalar execution count, and replacement of the latest safe error summary rather than accumulation of exception payloads.

No retry, catch-up, overlap, or task-spawn path may grow without a configured finite maximum.

Fixed and exponential retry retain one deadline, upcoming attempt, and original planned timestamp per job, with no retry list or payload history. Attempts are capped at 64; exponential delay saturates at its configured maximum; and only the safe `handler-error` category is retryable. Misfire skip/fire-once performs at most one dispatch per due job in a tick. Catch-up retains no missed-occurrence queue and reports when its known coalesced count is truncated. Queue-one overlap retains exactly one pending timestamp and one bounded observation cursor per job rather than an occurrence list; later observed overlaps are discarded.

Retries cannot make side effects exactly once. Applications must make side-effecting handlers idempotent or use their own transactional deduplication because a handler may commit an effect before raising.

## Residual risks and application obligations

- A trusted handler, listener, clock, or custom trigger can read process secrets, perform I/O, mutate external state, consume CPU/memory, or block forever. Chronos does not sandbox application code.
- Inline execution means handler and synchronous listener latency delays the owning poll/request path. Nox cooperative cancellation cannot enforce a timeout for non-awaiting work.
- A caller can repeatedly invoke `tick()` and therefore repeatedly spend the documented finite work budget. Rate limiting the external polling boundary belongs to the application.
- Public `0.x` values are ordinary mutable Nox objects. Applications must not mutate internal fields or share a scheduler across workers/threads as if it were synchronized.
- Job IDs, handler keys, serialized configuration, printable cron diagnostic tokens, and event timing are observable to application code. Do not put credentials or private payloads in identifiers, expressions, names, metadata, or store records.
- In-memory operation provides no crash durability, delivery guarantee, cross-process coordination, or exactly-once side effects. Side-effecting handlers require application-level idempotency.

## Verification evidence

`tests/cron_test.nox` verifies input length, malformed syntax, control-character rejection, exact structured tokens, and omission of user-controlled tokens from the base exception message. `tests/scheduler_policy_test.nox` constructs multiple maximum-count catch-up jobs, verifies that one candidate snapshot stops at the global dispatch ceiling, and proves deferred work remains due on the next tick. Existing executor, event, job, retention, retry, overlap, shutdown, and API-contract tests cover safe handler categories, listener isolation, bounded metadata/history, finite policy state, terminal lifecycle, and supported surface behavior on LLVM and QBE.

## Persistence and distributed work

The experimental SQLite adapter is data-only. It uses fixed SQL plus parameterized values, validates loaded rows, rejects unsupported versions, and replaces raw backend diagnostics with a fixed message. Its database path is trusted configuration, its connection is single-owner, and it provides no encryption; configurations must not contain secrets.

The supported SQLite scope covers single-owner process restart, tested migration rollback and bounded fixed outcomes. Power-loss durability, backup and restore procedures, file protection and path confinement depend on the deployment. The [runtime credential example](persistence.md#runtime-credentials) verifies that an application can keep credential values outside stored definitions and outcomes.
