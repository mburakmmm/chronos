# Chronos public API

Status: Stable core API for Chronos 1.0.0.

This document is the authoritative Chronos API allowlist. Nox 2.2.126 supports opt-in `__all__` enforcement, used by `background`, `handler_registry` and `persistent_scheduler`. Other internal imports may still be reachable. Applications pinned to an earlier development commit should follow the [migration guide](migration-guide.md).

## Stability labels

- **Stable:** the frozen 1.0 surface below. From 1.0 onward, incompatible changes to its documented signatures or guarantees require a major release.
- **Experimental:** tested in the documented configuration and subject to change with migration notes.
- **Deprecated:** still supported temporarily, with a documented replacement and removal target. There are no Deprecated names today.
- **Internal:** implementation detail with no compatibility promise. This includes names outside the supported surface, leading-underscore helpers, mutable implementation storage, and everything under `proofs/` and `benchmarks/`.

Methods and fields are supported only when their contract is explicitly described in this document. Constructors for factory-created/result/event types are Internal unless the constructor is explicitly documented.

## Supported surface

| Module | Supported names |
|---|---|
| `errors` | `ChronosError`, `InvalidDurationError`, `TimeRangeError`, `CronParseError`, `CronSearchLimitError`, `InvalidJobError`, `DuplicateJobError`, `JobNotFoundError`, `SchedulerStateError`, `InvalidEventError`, `EventListenerLimitError`, `InvalidPolicyError`, `StoreError`, `InvalidStoredJobError`, `StoreConflictError`, `StoreCorruptionError`, `UnsupportedStoreVersionError`, `UnknownHandlerError` |
| `time` | `MIN_MS`, `MAX_MS`, `UtcInstant`, `MonotonicInstant`, `Duration`, `add_duration`, `subtract_duration`, `add_monotonic_duration`, `elapsed_between`, `multiply_duration`, `require_positive_interval` |
| `clock` | `Clock`, `FakeClock` |
| `system_clock` | `SystemClock` |
| `trigger` | `UtcTrigger`, `MonotonicTrigger`, `OnceTrigger`, `DelayTrigger`, `FixedRateTrigger`, `FixedDelay` |
| `cron` | `CronSchedule`, `CronTrigger`, `parse` |
| `job` | `Job`, `JobContext`, `JobMetadata`, `make_utc_job`, `make_utc_job_with_policies`, `make_monotonic_job`, `make_monotonic_job_with_policies`, `make_fixed_delay_job`, `make_fixed_delay_job_with_policies` |
| `policy` | `JobPolicies`, `MisfirePolicy`, `OverlapPolicy`, `RetryPolicy`, `skip_misfires`, `fire_once_misfires`, `catch_up_misfires`, `forbid_overlap`, `queue_one_overlap`, `no_retry`, `fixed_retry`, `exponential_retry`, `default_job_policies` |
| `events` | `ChronosEvent` and the documented `EVENT_*` constants |
| `scheduler` | `Scheduler`, `TickResult` |
| `store` | `JobStore`, `StoredJobDefinition`, `make_stored_job_definition` |
| `sqlite_store` | `SQLiteJobStore`, `open_sqlite_store` |
| `handler_registry` | `HandlerRegistry` |
| `job_codec` | `encode_once_utc`, `encode_cron_utc`, `encode_policies`, `restore_utc_job` |
| `stored_once` | `dispatch_stored_once` |
| `stored_cron` | `STORED_CRON_KIND`, `encode_stored_cron`, `dispatch_stored_cron` |
| `timezone` | `TimezoneError`, `ZoneRules`, `ZoneTransition` (provider contract) |
| `timezone_civil` | `ZoneProvider` |
| `stored_zoned_cron` | `ZONED_CRON_KIND`, `encode_zoned_cron`, `migrate_zoned_cron` |
| `persistent_scheduler` | `PersistentScheduler`, `PersistentPollResult` |

The following previously tempting entry points are explicitly **Internal**: `InvalidTriggerError`; `CronField`; `UtcJob`, `MonotonicJob`, and `FixedDelayJob`; `RegisteredJob` and `JobRegistry`; `ExecutionOutcome` and `InlineExecutor`; `EventDispatcher`; `ScheduledEntry` and `DueItem`; raw scheduler/policy/event state, kind, and bound constants; `copy_job_policies`; and every leading-underscore helper. Applications should use factories and `Scheduler` forwarding methods instead.

Persistence schema/format constants, store validation/copy helpers and the direct `StoredJobDefinition` constructor are Internal.

## Stable surface for 1.0

The frozen surface covers the manually driven, in-process scheduler. Each entry refers to its documented constructors, methods, fields and observable behavior below.

| Area | Stable names |
|---|---|
| Clock and time | `Clock`, `FakeClock`, `SystemClock`, `UtcInstant`, `MonotonicInstant`, `Duration`, `MIN_MS`, `MAX_MS`, `add_duration`, `subtract_duration`, `add_monotonic_duration`, `elapsed_between`, `multiply_duration`, `require_positive_interval` |
| Triggers and cron | `UtcTrigger`, `MonotonicTrigger`, `OnceTrigger`, `DelayTrigger`, `FixedRateTrigger`, `FixedDelay`, `CronSchedule`, `CronTrigger`, `parse` |
| Jobs and policies | `Job`, `JobContext`, `JobMetadata`, `make_utc_job`, `make_monotonic_job`, `make_fixed_delay_job`, `JobPolicies`, `MisfirePolicy`, `OverlapPolicy`, `RetryPolicy`, `skip_misfires`, `fire_once_misfires`, `catch_up_misfires`, `forbid_overlap`, `queue_one_overlap`, `no_retry`, `fixed_retry`, `exponential_retry`, `default_job_policies` |
| Scheduler and observability | `Scheduler`, `TickResult`, `ChronosEvent` and the documented `EVENT_*` constants |
| Core error types | `ChronosError`, `InvalidDurationError`, `TimeRangeError`, `CronParseError`, `CronSearchLimitError`, `InvalidJobError`, `DuplicateJobError`, `JobNotFoundError`, `SchedulerStateError`, `InvalidPolicyError`, `InvalidEventError`, `EventListenerLimitError` |

Supported names outside this table remain Experimental. This includes the background worker, optional persistence and timezone APIs, framework examples, and the compatibility `_with_policies` factories. [Release roadmap](roadmap.md)

## `chronos.background` — Experimental, unreleased

`start_background(factory, max_jobs) -> BackgroundScheduler` launches one hosted Nox task. `factory` has type `() -> (JobContext) -> None`. It runs inside the worker and returns one trusted handler. The handler can route by `JobContext.job_id` and can build and retain state in the factory. `max_jobs` is 1–10,000. Job creation, callback execution and state inspection all run inside the worker. The caller must serialize calls to a session and await each control operation. Use `await spawn worker.submit(...)` and the same form for `collect`, `stop` and `join`.

| `BackgroundRequest(action, job_id, milliseconds=0)` action | Meaning |
|---|---|
| `at` | Schedule a UTC epoch millisecond. A time already past at registration is retained as completed without invoking the handler. |
| `after` | Schedule a monotonic delay in milliseconds from worker registration. Zero is eligible immediately. |
| `remove` | Remove a registered job and its retained state. |
| `inspect` | Retrieve a snapshot. |

`submit(request)` returns `accepted`, `busy`, `closed` or `invalid-request`. `accepted` reserves the only request slot and snapshots the request fields. `collect(timeout)` takes a `Duration` and returns `BackgroundReply`. The `status` is `ok`, `invalid-request`, `duplicate`, `not-found`, `pending`, `empty`, `stopped` or `worker-failed`. `pending` means the caller can collect again. The same command remains in flight. If the task terminates before replying, `stopped` or `worker-failed` gives no confirmation of the command's effect. `ok` from add or inspect includes `time_domain`, optional `next_ms`, `completed`, `outcome` and `error_category`. The worker retains at most the latest outcome per registered job. Remove completed jobs to reuse their IDs and release capacity.

`stop()` requests cooperative shutdown and closes admission. `wait(timeout)` synchronously checks for task completion within a `Duration`. `join()` awaits the terminal `stopped` or `worker-failed` status. A non-returning factory or callback can delay shutdown indefinitely. Each session runs callbacks sequentially. The worker is in-memory and schedules one-shots and delays. [Concurrent execution details](concurrency.md#background-scheduling) · [Runnable example](../examples/background.nox)

## `chronos.errors`

### `ChronosError`

Base class for Chronos-specific errors.

### `InvalidDurationError`

Raised when a duration or duration multiplier violates a nonnegative/positive duration contract.

### `TimeRangeError`

Raised before a timestamp or duration operation would overflow, underflow, reverse a monotonic interval, or construct an invalid monotonic value.

Callers should branch on the exception class, not message text.

### Cron errors

- `CronParseError`: invalid cron syntax; `field_name` and bounded printable `token` identify the rejected input. The default exception message omits the user-controlled token; control-character and non-ASCII failures use an empty token. Explicitly accessed tokens remain untrusted data.
- `CronSearchLimitError`: a valid expression produced no match within the bounded search horizon or transition limit.

### Job errors

- `InvalidJobError`: invalid job configuration, bounded resource violation, or registry invariant failure.
- `DuplicateJobError`: an ID is already present; `job_id` contains the rejected ID.
- `JobNotFoundError`: an operation targeted an absent ID; `job_id` contains that ID.
- `SchedulerStateError`: an operation is invalid for the scheduler lifecycle; `state` contains the observed state.
- `InvalidEventError`: an event or listener-capacity configuration violates the event contract.
- `EventListenerLimitError`: listener registration exceeded the scheduler's configured capacity; `limit` contains that capacity.
- `InvalidPolicyError`: a policy kind, bound, attempt, delay, or occurrence count violates the finite policy contract.

### Store errors

- `StoreError`: base class for optional persistence boundary failures.
- `InvalidStoredJobError`: a stored definition violates identity, size, timestamp, or revision bounds.
- `StoreConflictError`: a compare-and-swap create/update/delete observed a missing, duplicate, stale, or skipped revision. Its `job_id`, `expected_revision`, and `actual_revision` fields describe the conflict without exposing stored configuration.
- `StoreCorruptionError`: an adapter found invalid persisted state. Its message is fixed and safe; `category` identifies an adapter-defined safe reason without reflecting raw rows.
- `UnsupportedStoreVersionError`: persisted `component` has `found_version` rather than `supported_version`.
- `UnknownHandlerError`: the application registry lacks the stored handler key. The message is fixed. The `handler_key` field is untrusted diagnostic data.

## `chronos.time`

### `UtcInstant(epoch_ms)`

A Unix epoch millisecond value from `0` through signed `int64` maximum. Negative/pre-1970 values raise `TimeRangeError`. `as_epoch_ms()` returns the raw value.

### `MonotonicInstant(value_ms)`

A nonnegative monotonic counter value. It has no UTC meaning and cannot be converted to calendar time. `as_ms()` returns the counter value.

### `Duration(value_ms)`

A nonnegative elapsed duration in milliseconds. Negative input raises `InvalidDurationError`. `as_ms()` returns the raw duration.

### Arithmetic

- `add_duration(instant, duration) -> UtcInstant`
- `subtract_duration(instant, duration) -> UtcInstant`
- `add_monotonic_duration(instant, duration) -> MonotonicInstant`
- `elapsed_between(start, end) -> Duration`
- `multiply_duration(duration, factor) -> Duration`
- `require_positive_interval(duration) -> Duration`

All operations reject invalid input or overflow before Nox's wrapping integer arithmetic can occur.

`MIN_MS` (`0`) and `MAX_MS` expose the supported UTC/duration millisecond bounds.

## `chronos.clock`

### `Clock`

A structural protocol with:

- `now_utc() -> UtcInstant`
- `now_monotonic() -> MonotonicInstant`

### `FakeClock(utc_ms, monotonic_ms)`

A deterministic clock for tests and externally driven simulations.

- `advance(duration)` advances UTC and monotonic values atomically.
- `jump_utc_ms(delta_ms)` simulates a wall-clock correction without changing monotonic time.
- `set_utc_ms(utc_ms)` sets wall time without changing monotonic time.

Failed `advance` operations leave both values unchanged.

`chronos.clock` is pure and type-checks in Nox's freestanding profile.

## `chronos.system_clock`

### `SystemClock`

Production `Clock` implementation:

- UTC comes from `nox.time.now_ms()`.
- monotonic elapsed time comes from suspend-inclusive `nox.time.boot_ms()`.

This module requires Nox's hosted `clock` capability and is unavailable in the freestanding profile.

## `chronos.trigger`

Calendar and elapsed-time triggers use distinct protocols so UTC and monotonic values cannot be mixed.

### `UtcTrigger`

Structural protocol with strictly-exclusive `next_fire_after(reference)` and inclusive `next_fire_at_or_after(reference)` operations.

### `MonotonicTrigger`

Structural protocol with the same exclusive/inclusive pair for `MonotonicInstant`.

Schedulers use the inclusive operation only to preserve an occurrence exactly at registration/enable time. Recurrence uses the exclusive operation so every next result advances.

### `OnceTrigger(target)`

Returns its UTC target only when the target is strictly after the reference, otherwise `None`.

### `DelayTrigger(registered_at, delay)`

Calculates one monotonic deadline from registration time plus a nonnegative duration. It returns that deadline only while it remains strictly after the reference.

### `FixedRateTrigger(anchor, interval)`

Produces monotonic occurrences anchored to the original start. The interval must be greater than zero. The next occurrence is calculated mathematically without repeated addition, so callback duration and long gaps do not shift the anchor.

### `FixedDelay(delay)`

Stores a positive fixed-delay configuration. `next_after_completion(completed_at)` returns completion plus delay. Scheduler state owns the completion timestamp; fixed-delay is not treated as fixed-rate recurrence.

## `chronos.cron`

### `parse(expression) -> CronSchedule`

Parses the bounded five-field UTC dialect documented in `docs/cron.md`. Malformed input raises `CronParseError`, which records the field name and bounded offending token.

### `CronSchedule.next_fire_after(reference) -> UtcInstant`

Returns the first UTC minute boundary strictly after `reference`. The algorithm jumps calendar fields and days rather than scanning every minute.

If a syntactically valid expression has no match within eight calendar years or 100,000 transitions, it raises `CronSearchLimitError`. Timestamp overflow raises `TimeRangeError` and is distinct from both parse and search errors.

Parsing normalizes allowed values to sorted unique values. Whether a field was written exactly as `*` remains significant for DOM/DOW semantics. The `CronField` representation and its mutable storage are Internal.

`next_fire_at_or_after(reference)` preserves a matching exact minute boundary. `matches(candidate)` reports whether a minute-aligned UTC instant matches the schedule.

### `CronTrigger(schedule)`

Adapts an already parsed `CronSchedule` to the optional-return `UtcTrigger` protocol without parsing the expression again. Search-limit and time-range failures remain explicit exceptions.

## `chronos.job`

### Job construction

- `make_utc_job(job_id, name, trigger, handler, enabled, created_at, metadata, policy_config=None) -> Job`
- `make_monotonic_job(job_id, name, trigger, handler, enabled, created_at, metadata, policy_config=None) -> Job`
- `make_fixed_delay_job(job_id, name, schedule, registered_at, handler, enabled, created_at, metadata, policy_config=None) -> Job`
- `make_utc_job_with_policies(..., policy_config) -> Job`
- `make_monotonic_job_with_policies(..., policy_config) -> Job`
- `make_fixed_delay_job_with_policies(..., policy_config) -> Job`

The factories create the supported UTC or monotonic job subtype. Omitting `policy_config` or passing `None` uses the defaults. The `_with_policies` variants still accept a required `JobPolicies` argument. `Job.policy_config()` returns a defensive copy. `Job` is the shared inspection view. Direct construction of `Job` or its concrete subtypes is Internal.

`job_id` is 1–128 ASCII bytes using letters, digits, `.`, `-`, `_`, or `:`. Names are 1–256 UTF-8 bytes. Each job owns a defensive copy of at most 16 `JobMetadata` entries; keys are bounded identifiers and values are at most 256 bytes.

Handlers have the verified type `(JobContext) -> None`. A context carries `job_id`, an explicit `time_domain` (`utc` or `monotonic`), `scheduled_time_ms`, and a positive attempt number. The domain must be checked before interpreting the millisecond value.

Chronos retains only the latest fixed status, bounded safe error category, completion timestamp, and total execution count. `Job.last_completion_utc_ms` is an integer after a completion and `None` before the first completion. Arbitrary results, exception messages, and history are not retained. Direct `run`, `set_enabled`, `record_success`, and `record_failure` calls are Internal scheduler/executor operations.

### Trigger access — Internal

- `trigger_kind() -> str`
- `time_domain() -> str`
- `next_utc_after(reference) -> UtcInstant | None`
- `next_utc_at_or_after(reference) -> UtcInstant | None`
- `next_monotonic_after(reference) -> MonotonicInstant | None`
- `next_monotonic_at_or_after(reference) -> MonotonicInstant | None`
- `next_monotonic_after_completion(completed_at) -> MonotonicInstant`

Calling the wrong-domain method raises `InvalidJobError`.

`make_fixed_delay_job` stores a `FixedDelay` configuration. Its first deadline is the registration timestamp plus the delay. Recurrence starts the delay from the terminal monotonic completion. [Runnable fixed-delay example](../examples/fixed_delay.nox)

## `chronos.store` — Experimental contract only

`StoredJobDefinition` is a bounded serializable definition containing a job ID/name, handler key and opaque handler configuration, trigger kind/configuration, policy configuration, enabled state, UTC creation/update times, compare-and-swap revision, and explicit format versions. It never contains a callback, closure, function pointer, live connection, or running scheduler state.

`make_stored_job_definition(...)` fills the currently supported format versions and validates all bounds. Handler configuration may be empty; trigger and policy configuration may not. Each configuration string is limited to 16,384 bytes and rejects embedded NUL. The values are untrusted data and are not interpreted by this contract.

`JobStore` is a structural protocol with `load`, `load_all`, `put`, `delete`, and `close`. `put(definition, 0)` means create revision `1`; updates require the stored revision to equal `expected_revision` and the replacement revision to be exactly one greater. Delete also requires an exact revision. Implementations return defensive definitions.

The optional `sqlite_store` module implements this contract for one application-owned SQLite connection. `open_sqlite_store(path)` opens schema version 2 and atomically upgrades version 1. `SQLiteJobStore` provides the protocol operations and idempotent `close()`. The adapter uses prepared bindings and atomic revision-checked SQL statements, validates rows on load, and redacts raw database diagnostics.

`SQLiteJobStore.record_outcome(job_id, revision, status) -> bool` stores one fixed delivery status for the current revision. It returns false for an absent job, a stale revision, or an already recorded revision. `load_outcome(job_id) -> str | None` returns a recorded status only for the current definition revision. See [durable outcomes](persistence.md#optional-durable-outcomes) for caller and crash semantics.

`Scheduler` has an application-driven in-memory lifecycle. See [optional persistence](persistence.md) for the scope of records and reopening.

## `chronos.handler_registry` — Experimental

`HandlerRegistry()` creates an application-owned registry. `register(key, callback)` accepts a trusted `(JobContext, str) -> None` callback and the same bounded, case-sensitive key format as `StoredJobDefinition`. Duplicate keys and registrations beyond 1,024 distinct keys raise `StoreError`.

`bind(definition) -> (JobContext) -> None` validates the stored definition, resolves its key and captures its handler configuration. Unknown keys raise `UnknownHandlerError`. Binding performs no application callback. The returned callback accepts the execution context and calls the registered function with the captured configuration as opaque text. The application is responsible for interpreting it and constructing the trigger and policies.

## `chronos.job_codec` — Experimental

- `encode_once_utc(target: UtcInstant) -> str` produces the trigger configuration for kind `once-utc`.
- `encode_cron_utc(expression: str) -> str` validates the Chronos UTC cron grammar and preserves the expression for kind `cron-utc`. Invalid author input raises `CronParseError`.
- `encode_policies(config: JobPolicies) -> str` encodes the supported policy fields and checks scheduler policy compatibility.
- `restore_utc_job(definition, handlers) -> Job` validates format versions and fields, reconstructs the UTC trigger and policies, and binds the configured handler. The returned job preserves identity, enabled state and UTC record timestamps, with fresh execution counters and empty metadata. The application decides when to register it.

Malformed stored trigger or policy data raises `InvalidStoredJobError` without echoing the payload. Unknown versions and unknown handler keys keep their respective errors. See the [format reference](persistence.md#utc-definition-codec).

## `chronos.stored_once` — Experimental

`dispatch_stored_once(backend: JobStore, handlers: HandlerRegistry, job_id: str, now: UtcInstant) -> str` polls one stored UTC one-shot. The caller owns the store, clock and poll cadence. The function returns `missing`, `disabled` or `pending` for jobs that need no write. A due job is atomically disabled with a revision increment. The result is `skipped` for a misfire discarded by policy, `succeeded` if the callback returns or `handler-failed` if it raises. Callback exception text is discarded. A write error or revision conflict propagates before any callback runs.

This path requires retry policy `none` and a store that commits the revision compare-and-swap before returning from `put`. A process exit between commit and invocation can leave the callback unstarted. Use a single owner with the verified SQLite adapter. See [one-shot delivery guarantees](persistence.md#at-most-once-utc-one-shot-dispatch).

## `chronos.stored_cron` — Experimental

`encode_stored_cron(expression, start)` initializes the persistent cursor at the first UTC match at or after `start`. Use the encoded value as `trigger_config` and `STORED_CRON_KIND` as `trigger_kind`.

`dispatch_stored_cron(backend, handlers, job_id, now) -> str` uses the same result strings as `dispatch_stored_once`. It advances the revision and next occurrence before a callback runs, while keeping the job enabled. It supports `skip` and `fire-once` with retry disabled. The caller owns the polling loop. See [cron delivery semantics](persistence.md#at-most-once-utc-cron-dispatch).

## Zoned cron providers and persistence — Experimental

`ZoneProvider` supplies `version() -> str` and `rules_for(zone_name) -> ZoneRules`. Chronos checks the exact version before reading the explicitly named zone. A provider raises `TimezoneError` for unknown zones and returns fresh `ZoneRules(start_utc_ms, end_utc_ms, initial_offset_seconds, transitions)` data. The start offset is effective at the inclusive start. Each `ZoneTransition(utc_ms, offset_seconds)` gives the new offset at an instant strictly within coverage. At most 512 transitions are allowed in a table. Applications can generate an IANA provider with the [documented generator](timezone-design.md#generate-an-application-provider).

Chronos converts exceptions from provider methods into fixed `TimezoneError` messages. During a persistent tick, the affected watch returns `schedule-error` without committing its cursor. Later watches remain eligible.

`encode_zoned_cron(provider, version, zone_name, expression, fold, gap, start) -> str` initializes the cursor at the first eligible UTC instant at or after `start`. Set `trigger_kind` to `ZONED_CRON_KIND`. Fold values are `first`, `last`, `both` and `neither`. Gap policy is `skip`. The function validates all inputs and fails if there is no covered occurrence.

`migrate_zoned_cron(backend, old_provider, new_provider, new_version, job_id, expected_revision, cutoff) -> None` is an explicit revision-checked write. Migrating an active record preserves its enabled flag and requires a different ruleset version. The same operation resumes an exhausted record with extended coverage and an explicit UTC cutoff at or after its last recorded update. See [migration and exhaustion rules](timezone-design.md#stored-ruleset-migration).

## `chronos.persistent_scheduler` — Experimental

`PersistentScheduler(backend, handlers, clock, max_jobs, zone_provider=None)` accepts a caller-owned `JobStore`, handler registry and clock, with a capacity of 1–1,024 watches. Pass a provider for zoned jobs. `watch(job_id)` adds a unique ID and `unwatch(job_id) -> bool` removes it and its retained outcome. Watch changes require the `created` or idle `running` state. The application writes definitions through the store.

`state()`, `start()` and `stop()` manage `created`, `running`, `stopping` and `stopped`. A running start and repeated stops are idempotent. Stop is terminal. A stop during dispatch lets the current synchronous operation finish and prevents later watched jobs from starting. The application closes the store.

`tick() -> list[PersistentPollResult]` requires a running, idle scheduler. It visits watched IDs once in watch order, reading UTC separately before each job. Each result exposes `job_id` and `status`. Alongside the dispatch statuses, per-job faults return `invalid-definition`, `unknown-handler`, `conflict`, `store-error`, `schedule-error` or `timezone-unavailable`. The last status indicates a zoned definition without a configured provider. A caller-supplied clock failure aborts the tick. `latest_outcome(job_id) -> str | None` retains the most recent status other than `pending`, `disabled`, `missing` or `exhausted` for each watch. See [persistent scheduler lifecycle](persistence.md#persistent-scheduler-lifecycle).

`PersistentPollResult.committed_revision` is positive for `succeeded`, `handler-failed` and `skipped`, and zero otherwise. Applications may pass these terminal results to SQLite for explicit recording.

Pending or skipped occurrences require no handler. For a due execution, `unknown-handler` leaves the occurrence unconsumed. This applies to UTC one-shots, UTC cron and zoned cron.

## `chronos.registry` — Internal

`JobRegistry` and `RegisteredJob` are scheduler implementation details. Applications use `Scheduler` registration and inspection methods. The current registry is bounded to 10,000 jobs and preserves the following product behavior:

- `add(job)` rejects duplicates; it never replaces implicitly.
- `find(job_id) -> Job | None` and `get(job_id) -> Job` inspect jobs.
- `list_jobs() -> list[Job]` returns a new list in lexical job-ID order.
- `enable(job_id, updated_at)` and `disable(job_id, updated_at)` update scheduling eligibility.
- `remove(job_id) -> Job` removes future registry ownership and returns the job.
- `contains(job_id)` and `count()` inspect registry state.

Removal does not interrupt a handler. The standalone registry permits ID reuse after removal; the manual scheduler rejects reuse while an execution with that ID remains active.

## `chronos.executor` — Internal

`InlineExecutor` and `ExecutionOutcome` are not extension points in `0.4.0`. The scheduler invokes trusted handlers synchronously, contains handler exceptions as the safe category `handler-error`, and makes no timeout-enforcement claim. A future executor interface requires a separately verified public design.

## `chronos.events`

### `ChronosEvent`

A validated lifecycle payload with:

- `kind`;
- bounded `job_id` or an empty ID for scheduler lifecycle events;
- `time_domain`, `has_scheduled_time`, and `scheduled_time_ms`;
- actual UTC and monotonic start/end observations;
- monotonic `duration_ms`;
- `attempt`;
- safe `error_category`.

Kinds are exported as `EVENT_REGISTERED`, `EVENT_SCHEDULED`, `EVENT_STARTED`, `EVENT_SUCCEEDED`, `EVENT_FAILED`, `EVENT_MISFIRED`, `EVENT_SKIPPED`, `EVENT_COALESCED`, `EVENT_OVERLAP_QUEUED`, `EVENT_OVERLAP_SKIPPED`, `EVENT_RETRIED`, `EVENT_CANCELLED`, `EVENT_SCHEDULER_STARTED`, and `EVENT_SCHEDULER_STOPPED`.

`coalesced_count` and `coalesced_truncated` are meaningful only for `EVENT_COALESCED`. A truncated count is a bounded known lower bound, not a claim that the complete backlog was enumerated.

### `EventDispatcher(max_listeners)` — Internal

Stores zero through the internal limit of 64 synchronous listeners. It retains no event queue or history. Scheduler consumers use `Scheduler.add_listener`, `listener_count`, and `listener_failure_count`; direct dispatcher construction and emission are unsupported.

See `docs/events.md` for field semantics, ordering, reentrancy, retention, and security boundaries.

## `chronos.policy`

This configuration/calculation surface remains pure. `JobPolicies(misfire, overlap, retry)` bundles the three factory-created policies. Construct individual policies with the named factory functions; direct `MisfirePolicy`, `OverlapPolicy`, and `RetryPolicy` constructors and raw kind/bound constants are Internal. Explicit job factories accept the bundle; scheduler dispatch implements skip/fire-once/catch-up, forbid/queue-one, no-retry, fixed retry, and exponential retry under documented combination limits.

### `MisfirePolicy`

- `skip_misfires(grace_period)`
- `fire_once_misfires(grace_period)`
- `catch_up_misfires(grace_period, max_catch_up_count, max_evaluation_steps)`
- `action_for_lateness(lateness) -> str`
- `dispatch_limit(available_occurrences, lateness) -> int`
- `evaluation_limit(available_occurrences) -> int`

Grace uses milliseconds and an inclusive boundary. Per-job catch-up dispatch is capped by `MAX_CATCH_UP_COUNT` (1,024) and evaluation by `MAX_CATCH_UP_EVALUATION_STEPS` (10,000). The scheduler additionally applies the same numeric ceilings globally across all catch-up jobs in one tick; later jobs remain due when the global budget is exhausted.

`default_job_policies()` returns fire-once with maximum grace, forbid, and no-retry. Chronos makes defensive policy copies internally; `copy_job_policies` is not public. Fixed and exponential retry are accepted except with catch-up or queue-one. Catch-up is accepted except for completion-anchored fixed-delay jobs.

### `OverlapPolicy`

`forbid_overlap()` retains no pending occurrence. `queue_one_overlap()` retains at most one planned occurrence observed by a same-thread nested tick. Both have `max_concurrent_runs = 1`; an `allow` configuration is rejected until a concurrent executor and shared-state safety are verified.

### `RetryPolicy`

- `no_retry()`
- `fixed_retry(delay, max_attempts)`
- `exponential_retry(base_delay, maximum_delay, max_attempts)`
- `should_retry_after(completed_attempt) -> bool`
- `delay_before_attempt(attempt) -> Duration`

Attempts include the initial execution and are capped by `MAX_RETRY_ATTEMPTS` (64). Exponential delay saturates at the configured maximum without integer overflow. See `docs/policies.md` for exact semantics and current non-integration limits.

## `chronos.scheduler`

### `Scheduler(clock, max_jobs, max_listeners=16)`

Creates an application-owned manual scheduler with injected `Clock`, bounded `JobRegistry`, bounded synchronous listeners, and inline executor.

- `state() -> str`
- `start()` / `stop()`
- `add(job) -> None` / `remove(job_id) -> Job`
- `enable(job_id)` / `disable(job_id)`
- `list_jobs() -> list[Job]`
- `next_run_utc(job_id) -> UtcInstant | None`
- `next_run_monotonic(job_id) -> MonotonicInstant | None`
- `next_retry_monotonic(job_id) -> MonotonicInstant | None`
- `is_completed(job_id) -> bool`
- `add_listener(listener) -> None`
- `listener_count() -> int`
- `listener_failure_count() -> int`
- `tick() -> TickResult`

`TickResult` exposes `succeeded`, `failed`, `skipped`, `misfired`, `policy_skipped`, `catch_up_dispatched`, `coalesced`, `coalesced_truncated`, `overlap_queued`, `overlap_skipped`, `retry_dispatched`, `retries_scheduled`, and `dispatched()`.

`stop()` is terminal and idempotent. With no active callback it stops immediately. From an active inline handler it marks the scheduler as stopping, lets that handler return, then stops without starting remaining snapshot, retry, or queued-overlap work. There is no force-cancel, restart, background join, or execution-timeout API in the manual scheduler.

Exact registration boundaries are inclusive. Recurring calculation is exclusive. UTC eligibility uses wall time, while elapsed deadlines and fixed-delay completion use monotonic time. Due work is ordered by domain (UTC first), planned time, and lexical job ID. See [scheduler lifecycle and misfires](scheduler.md).

## Supported consumer imports

For a dependency aliased as `chronos`:

```nox-fragment
from chronos.clock import Clock, FakeClock
from chronos.cron import CronSchedule, CronTrigger, parse
from chronos.errors import ChronosError, CronParseError, CronSearchLimitError, DuplicateJobError, EventListenerLimitError, InvalidDurationError, InvalidEventError, InvalidJobError, InvalidPolicyError, JobNotFoundError, SchedulerStateError, TimeRangeError
from chronos.events import ChronosEvent, EVENT_CANCELLED, EVENT_COALESCED, EVENT_FAILED, EVENT_MISFIRED, EVENT_OVERLAP_QUEUED, EVENT_OVERLAP_SKIPPED, EVENT_REGISTERED, EVENT_RETRIED, EVENT_SCHEDULED, EVENT_SCHEDULER_STARTED, EVENT_SCHEDULER_STOPPED, EVENT_SKIPPED, EVENT_STARTED, EVENT_SUCCEEDED
from chronos.job import Job, JobContext, JobMetadata, make_fixed_delay_job, make_fixed_delay_job_with_policies, make_monotonic_job, make_monotonic_job_with_policies, make_utc_job, make_utc_job_with_policies
from chronos.policy import JobPolicies, MisfirePolicy, OverlapPolicy, RetryPolicy, catch_up_misfires, default_job_policies, exponential_retry, fire_once_misfires, fixed_retry, forbid_overlap, no_retry, queue_one_overlap, skip_misfires
from chronos.scheduler import Scheduler, TickResult
from chronos.system_clock import SystemClock
from chronos.time import MAX_MS, MIN_MS, Duration, MonotonicInstant, UtcInstant
from chronos.trigger import DelayTrigger, FixedDelay, FixedRateTrigger, MonotonicTrigger, OnceTrigger, UtcTrigger
```

These imports work at the project root and in a fetched Git dependency under the `chronos` alias on Nox 2.2.126. If the manifest uses a different alias, use that alias in your imports.

## Contract verification

`tests/api_contract_test.nox` uses package-qualified imports to exercise checked time arithmetic, clock adapters, trigger boundaries, cron matching, policy bounds, job factories, events and scheduler lifecycle on LLVM and QBE.

The separate `scripts/verify_integrations.py` check runs the same API contract alongside standalone cron and scheduler examples against a fetched Git dependency. It exercises canonical and custom package aliases on LLVM and QBE.

The hosted SQLite check `python3 scripts/verify_integrations.py --persistence-consumer` exercises the Experimental store, codec, dispatch, scheduler and IANA APIs through the same fetched-package boundary.
