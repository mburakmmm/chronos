# Concurrency and execution model

Status: application-driven execution contract for Chronos 1.0. Current verification uses Nox 2.9.0.

## Portable baseline

Chronos MVP uses an application-owned manual-tick scheduler and an inline/synchronous executor.

- The application decides when to call `tick` or `poll`.
- Trigger evaluation never spawns tasks or sleeps.
- The inline executor invokes one trusted handler at a time.
- A handler failure is caught and recorded without stopping unrelated jobs.
- There is no hidden global task, worker thread, or scheduler singleton.

This mode is portable across the tested LLVM and QBE backends and keeps callback ownership explicit.

## Verified Nox task behavior

The Phase 0 concurrency proof ran on both backends and verified:

- `async def`, `spawn`, `Task[T]`, and `await`;
- bounded `Channel[T]` send/receive;
- exception propagation through `await`;
- cooperative `Task.cancel()` behavior;
- completion of cancelled pure work that never reaches an `await` point.

Cancellation is therefore not an execution timeout. Chronos will not advertise callback interruption or timeout enforcement for in-process handlers.

## Current backend findings

LLVM and QBE use the M:N task scheduler on the hosted profile. Nox 2.9.0 exposes application-level pool sizing. Chronos takes its pool from the host application. [Nox backend documentation](https://github.com/mburakmmm/nox-lang/blob/v2.9.0/docs/tools/backends.md)

Nox 2.1.111 documents and implements `nox.time.sleep_ms()` inside an async task as suspension of only the calling fiber on both backends. The latest two-task probe printed `fast sleeper` on LLVM and QBE. Calling `sleep_ms()` outside an async task still blocks the calling thread.

The earlier Nox 2.1.0 ordering probe was scheduling-order-sensitive and is not retained as evidence that task-local sleep blocks the complete QBE scheduler.

Nox 2.1.111 provides `Channel.wait(ms)` for a cooperative bounded timeout. A proof sends class-valued commands through `Channel[BackgroundCommand]`, wakes a worker, and performs bounded shutdown on both LLVM and QBE. This verifies building blocks, not transfer of a live Chronos scheduler or job registry across a spawned boundary.

## Background scheduling

The [worker ownership proof](../proofs/background_scheduler_ownership.nox) creates the actual `Scheduler`, `FakeClock`, `Job` instances and callback state inside a single task. Two capacity-one channels carry command data and scalar replies. One caller waits for each reply before sending another request. The proof covers startup acknowledgement, add, duplicate rejection, inspect, remove, an exact fake-clock deadline, stop acknowledgement and joining the task without dispatching the pending job. It passed on macOS arm64 with Nox 2.2.126 and 2.2.174 on LLVM and QBE. `python3 scripts/verify.py` reruns it on the CI toolchain.

The [worker wake proof](../proofs/background_scheduler_wake.nox) uses `SystemClock` and `Channel.wait(ms)`. The command channel wakes a waiting worker for an earlier registration or removal. The worker recomputes the wait after either change and calls `tick()` when the wait expires. A fake-clock check covers clock jumps, due work, completed and disabled jobs, monotonic retries and the largest supported deadline. The wait is the shortest eligible remaining duration, capped so UTC changes are rechecked even without a command. Each timestamp is compared against its own clock. The proof passed on macOS arm64 on LLVM and QBE with Nox 2.2.126 and 2.2.174.

The [worker lifecycle proof](../proofs/background_scheduler_lifecycle.nox) verifies the single-producer command contract. The caller reserves one slot before it sends a command. Admission returns immediately when that slot is occupied, regardless of whether the request is queued or running. A response timeout leaves the original request in flight. The caller can collect its late reply once or observe terminal worker completion. A terminal failure reports a fixed status. Without a reply, the caller has no confirmation that the command took effect and must avoid an automatic retry.

Stop uses a separate capacity-one channel, so it can take priority over a full command queue. The scheduler checks readiness before dispatch and after recording the current callback's outcome. In the proof a callback is active when the stop request arrives. The callback returns, the worker joins, and the second due callback never starts. A non-returning synchronous callback can still delay shutdown indefinitely. These checks passed on macOS arm64 with Nox 2.2.126 and 2.2.174 on LLVM and QBE. The proof also covers a buffered command at stop and a worker fault without a fabricated acknowledgement.

The unreleased [experimental worker](api.md#chronosbackground--experimental-unreleased) combines these contracts with `SystemClock`. It accepts UTC one-shots and monotonic delays. The caller owns one session and keeps its control calls sequential. A stop signal has a reserved wake-up slot, so a pending command cannot block stop admission. The worker checks stop before dispatch and after callback outcome recording. `wait(timeout)` bounds the caller's observation. It can return while a factory or callback is still active. The stable scheduler uses manual tick.

## Shutdown contract

Manual mode owns no background task and therefore exposes no artificial shutdown wait or timeout parameter. If no callback is active, `stop()` transitions directly to `stopped`. If an inline handler calls `stop()`, the scheduler enters `stopping`, lets only that trusted handler return, records its outcome, emits one terminal `scheduler-stopped` event, and starts no later due, catch-up, retry, or queued-overlap callback.

Repeated stop requests are idempotent. A stopped scheduler rejects `start()` and `tick()` and cannot restart. Pending in-memory schedule metadata may remain inspectable, but it has no execution path after terminal shutdown.

This is cooperative drain-current shutdown, not forceful callback cancellation. Nox task cancellation cannot interrupt non-awaiting work, and Chronos offers no immediate-stop or execution-timeout guarantee for inline handlers. The capability boundary is tracked as NXL-006. The cooperative `nox.tasks.with_timeout` helper added in 2.8.2 does not interrupt CPU work without an await or checkpoint. [Nox task documentation](https://github.com/mburakmmm/nox-lang/blob/v2.9.0/docs/stdlib/tasks.md)

## Reentrancy

User callbacks are invoked without iterating the live registry/schedule collections. A tick dispatches from a finite due snapshot and revalidates generation and current registry state before every callback. Additions become eligible on the next tick; removals invalidate pending snapshot entries. Active ID reuse is rejected until the inline callback returns. See `docs/architecture.md` ADR-002.

A handler may call `tick()` reentrantly. While an inline callback is active, that nested tick evaluates only the active job's next possible occurrence and defers unrelated callbacks to the owning outer tick. `forbid` drops the observed occurrence; `queue-one` stores at most one planned timestamp and never invokes it recursively. This state is bounded and safe for same-thread reentrancy only. It is not protected for calls from another OS thread and is not a concurrent-executor claim.

Fixed and exponential retry create no sleeper or task. The scheduler records one monotonic deadline and the application must call `tick()` at or after it. Attempts remain inline and sequential; regular recurrence is suspended until the chain terminates. Retry therefore adds no concurrent callback or cancellation guarantee.

Fixed-delay completion is sampled only after the inline callback returns. Chronos therefore does not confuse planned time, UTC completion metadata, and monotonic completion used for the next delay.

Lifecycle listeners are synchronous and run in registration order. Their exceptions are isolated per listener, but a slow listener delays inline dispatch. Mutation, start/stop, and nested tick calls from event delivery are rejected; handlers retain the generation-checked mutation behavior above. There is no event worker or unbounded event queue.
