# Nox limitations observed by Chronos

This file tracks compiler/runtime behavior encountered while implementing Chronos. It is intentionally separate from Chronos feature limitations. Entries remain open until the relevant Nox fix is verified with the recorded reproducer on every affected backend.

Original observations used Nox 2.1.0 on macOS arm64. The development branch pins Nox 2.9.0.

## Evidence summary

The Nox 2.9.0 audit used macOS arm64 with LLVM and QBE. The same backends reproduced NXL-011 through NXL-015 on Nox 2.2.174 and 2.2.183.

| Entries | Current evidence |
|---|---|
| NXL-001 | The representative proof and production model pass on 2.9.0. The exact original failure remains unreproduced. |
| NXL-002–005 and NXL-007–010 | The retained proofs or production paths pass on 2.9.0. |
| NXL-006 | Documented cooperative runtime behavior. Await and explicit checkpoint proofs pass on 2.9.0. |
| NXL-011 | Resolved. The returning literal loop prints `7`. |
| NXL-012 | Resolved. Both the alias and the parenthesized optional callable produce `False True` for the absent and supplied predicates. |
| NXL-013 | Resolved. An explicit `Slot.release()` call runs and the program exits normally. |
| NXL-014 | Resolved. The direct callable task argument prints `7`, and Chronos's captured factory passes the background package contract. |
| NXL-015 | Resolved. The exported protocol imports and dispatches successfully. The omitted protocol is still rejected as outside the public API. |

### Rechecking the recorded evidence

Run these commands from the Chronos checkout with Nox 2.9.0. `NOXC` can point to a specific Nox binary. Each script exercises LLVM and QBE.

| Entries | Command and expected result |
|---|---|
| NXL-001–008 and NXL-010 | `python3 scripts/verify.py` checks retained positive examples, cooperative cancellation and private-import rejection. The NXL-001 proof uses a representative program. |
| NXL-007 | `python3 scripts/reproduce_package_alias.py` prints `7` for the canonical and renamed consumers on both backends. |
| NXL-009 | `python3 scripts/verify_persistence.py` checks the embedded NUL with output `3 0 3`. |
| NXL-011–015 | `python3 scripts/verify.py` runs [the combined proof](proofs/limitations/background_language_fixes.nox), which prints `released`, `False True True` and `7`. It also checks rejection of [the private protocol import](proofs/limitations/private_protocol_import.nox). Standalone snippets are preserved below. |

## Nox 2.9.0 integration audit — 2026-12-11

The installed compiler reported `2.9.0`, commit `cb2ce843d2161ad12b8f2fc0193de20fbdeaebca`, target `aarch64-macos`. The changelog from the former 2.2.126 pin to 2.9.0 identifies these changes for Chronos. [Nox changelog](https://github.com/mburakmmm/nox-lang/blob/v2.9.0/CHANGELOG.md) · [Nox 2.9.0 release](https://github.com/mburakmmm/nox-lang/releases/tag/v2.9.0)

| Nox versions | Changes reviewed and effect on Chronos |
|---|---|
| 2.2.127–2.2.225 | The checker, code generator and driver moved to Nox. From 2.2.216 the published compiler uses the Nox implementation. From 2.2.212 native LLVM requires Clang instead of falling back to `zig cc`. Chronos exercises the resulting compiler on both backends. |
| 2.3–2.7 | Nox removed the Zig compiler fallback, added module re-exports and moved its native compiler build to `build.nox`. Nox 2.5.0 fixed binding strings with embedded NUL in SQLite. The retained read proof and the separate prepared-bind check both passed. Chronos's stored-data format still rejects embedded NUL. |
| 2.8.0 | CLI diagnostics, `version --json` and publish dry-run metadata. The JSON version output identifies the compiler build used here. |
| 2.8.1 | Fixes NXL-011–015, canonicalizes mixed local and qualified imports, and adds direct `await async_call(...)`. Chronos uses optional callable narrowing in the scheduler, passes the factory directly into the spawned worker and uses direct await in its background example. Git consumer proofs retain both aliases. |
| 2.8.2–2.8.5 | Adds cooperative `nox.tasks.with_timeout`, local path dependencies and toolchain fixes for Linux x64 QBE and Windows release builds. Chronos retains the Git lock/alias contract and its bounded observation API. |
| 2.9.0 | Adds `nox.atomic.Event` and application-level pool sizing. The worker continues using a bounded command channel for wakeups and inherits the application's task pool. The release provides all four archives consumed by Chronos CI. |

## Nox 2.2.126 integration audit — 2026-11-30

| Entry | Result and Chronos integration |
|---|---|
| NXL-001 | Production jobs use an optional integer for the most recent completion. Tests distinguish a missing completion from an epoch-zero completion. The exact original failing program was never recovered. |
| NXL-002 | List-parameter insertion passes on LLVM and QBE. |
| NXL-003 | The qualified shadowing proof passes on LLVM and QBE. |
| NXL-004 | The pre-epoch conversion proof passes. Chronos retains its explicit nonnegative UTC range. |
| NXL-005 | All three job factories accept an optional trailing policy across module boundaries. Existing direct calls and `_with_policies` entry points still work. |
| NXL-006 | The explicit checkpoint and await proofs pass. Uninstrumented computation still completes according to Nox's cooperative cancellation contract. |
| NXL-007 | **Resolved.** Nox 2.2.114 canonicalizes module identity using the dependency manifest name. The minimal fixture and real cron/scheduler consumers work under canonical and renamed aliases on LLVM and QBE with 2.2.126. |
| NXL-008 | `handler_registry` and `persistent_scheduler` enforce their opt-in `__all__` lists. Negative checks cover both backends. |
| NXL-009 | SQLite still preserves embedded NUL. Chronos rejects NUL as part of its stored-data format. |
| NXL-010 | The list-capturing closure proof passes on LLVM and QBE. |

The [2.2.114 source change](https://github.com/mburakmmm/nox-lang/commit/23c5368ed3f7193cf016e80c5c1e90eb3e561259) also improves optional narrowing and spawning from protocol-typed functions. Nox 2.2.119 through 2.2.126 add self-hosted code generation in stages. Chronos tests the released compiler's default LLVM and QBE paths. [Nox 2.2.126 release](https://github.com/mburakmmm/nox-lang/releases/tag/v2.2.126)

## Nox 2.2.108 follow-up — 2026-11-28

The checksum-verified macOS arm64 archive for [Nox 2.2.108](https://github.com/mburakmmm/nox-lang/releases/tag/v2.2.108) reproduced the 2.2.107 results below on LLVM and QBE. The standalone alias fixture prints `7` with the package's own name and reports `DuplicateDefinition: protocol already defined: Clock` with `schedulelib` on both backends. NXL-007 remains open. The cooperative checkpoint, SQLite NUL and persistent scheduler probes passed on both backends. This was a targeted audit.

## Nox 2.2.107 audit — 2026-11-28

The installed compiler reported `noxc 2.2.107`, matching the [latest official release at audit time](https://github.com/mburakmmm/nox-lang/releases/tag/v2.2.107). The results below are from macOS arm64 with LLVM and QBE.

| Entry | Reproduction on 2.2.107 |
|---|---|
| NXL-001 | Representative optional timestamp fields, typed trigger and captured handler work on both backends. The original larger failure has no exact reproducer. |
| NXL-002 | List-parameter insertion prints `7` on both backends. |
| NXL-003 | Original unqualified reproduction at Chronos `f78c252` and current qualified proof both print `1` on both backends. |
| NXL-004 | The pre-epoch sample prints `-432000000` on both backends. |
| NXL-005 | The importing consumer omits the optional argument on both backends. |
| NXL-006 | Cooperative cancellation works at an await or explicit `nox.tasks.checkpoint()`. Work with neither still completes on both backends. This is documented runtime behavior. |
| NXL-007 | **Open compiler bug.** Root self-import and canonical dependency imports work. A renamed dependency alias produces `DuplicateDefinition: protocol already defined: Clock` on both backends. |
| NXL-008 | A module with `__all__` rejects private imports on both backends. The legacy proof without an export list still permits them. |
| NXL-009 | SQLite returns three bytes with the NUL preserved at index 1 on both backends. |
| NXL-010 | A closure captures and mutates the list parameter on both backends. |

NXL-007 was the open compiler bug at this audit. The retained standalone fixture requires Git and Nox and runs with `python3 scripts/reproduce_package_alias.py`.

## Nox 2.2.70 audit

The following results are from macOS arm64. The 2.1.111 baseline was reproduced from the previous Chronos checkout for NXL-003, NXL-005, NXL-007 and NXL-010. For the remaining historical results, see the individual entries.

| Entry | 2.2.70 result |
|---|---|
| NXL-001 | Representative subclass, optional integer fields, typed trigger and captured handler pass on LLVM/QBE. The original failure was never reduced exactly. |
| NXL-002 | Retained list insertion proof passes on LLVM/QBE. |
| NXL-003 | Module shadowing proof with qualified imports passes on LLVM/QBE. |
| NXL-004 | Retained pre-epoch conversion returns `-432000000` on LLVM/QBE. Chronos's public epoch range remains unchanged. |
| NXL-005 | Existing importing consumer omits the default successfully on LLVM/QBE. |
| NXL-006 | Awaiting work cancels; non-awaiting work still completes. Cooperative cancellation remains a runtime contract. |
| NXL-007 | Self-import and a fetched canonical `chronos` dependency pass. A renamed `schedulelib` consumer exposes a duplicate `Clock` protocol on LLVM. |
| NXL-008 | Opt-in `__all__` rejects a private import from `handler_registry`. Legacy modules with no export list keep their original behavior. |
| NXL-009 | SQLite returns all three bytes and preserves NUL on LLVM/QBE. Chronos retains its own data-format validation. |
| NXL-010 | Retained captured-list proof passes on LLVM/QBE. |

The upstream [Nox 2.2.70 source and changelog](https://github.com/mburakmmm/nox-lang/tree/v2.2.70) contain the preceding releases. In particular, 2.2.5 introduced `__all__`. Version 2.2.63 fixed SQLite text NUL preservation and added wake-up on cancellation for blocked waits. That wake-up change is distinct from interrupting non-awaiting code.

## NXL-001 — production-shaped optional primitive fields reach unsupported codegen

Status: the representative proof and production optional completion timestamp pass on Nox 2.2.126 and 2.9.0 on LLVM/QBE. The original failure lacked a reliable reproducer.

Observed: 2026-11-10

Affected stage: code generation after successful type checking

A production-shaped job class containing `int | None` fields for next-run and completion timestamps passed `noxc check` but failed during code generation through the generic unsupported-codegen path. A small standalone optional-field probe succeeded, so this is not yet reduced to a reliable minimal reproducer; the failure appears to require the larger combination of subclasses, protocol-valued trigger fields, closure-valued handlers, and optional primitive fields.

The original workaround stored a boolean and an integer. `Job.last_completion_utc_ms` now stores an optional integer. The scheduler's internal due-index representation still uses an explicit presence bit.

Fix verification:

1. Restore optional timestamp fields in an isolated copy of the production-shaped job/scheduler model.
2. Run `noxc check`, LLVM execution, and QBE execution.
3. Remove the workaround only after both backends execute the job and scheduler tests.

## NXL-002 — mutating a class-valued list parameter with `insert` reaches unsupported codegen

Status: resolved in Nox 2.1.98; Chronos workaround retained because no refactor is required

Observed: 2026-11-10

Affected stage: code generation after successful type checking

A scheduler helper accepted `list[DueItem]` as a parameter and called `items.insert(index, candidate)`. Type checking succeeded, but code generation reached the generic unsupported-codegen path. Performing the same insertion on a locally owned `list[DueItem]` inside `_collect_due` compiles and runs on LLVM and QBE.

Minimal reproducer: `proofs/limitations/list_parameter_insert.nox`.

```text
noxc check proofs/limitations/list_parameter_insert.nox        -> no type errors
noxc run proofs/limitations/list_parameter_insert.nox          -> unsupported codegen
noxc run --backend qbe proofs/limitations/list_parameter_insert.nox -> unsupported codegen
```

Chronos workaround: do not mutate class-valued list parameters in this path; build and insert into the local result list.

Fix verification:

1. Run the retained reproducer on LLVM and QBE and confirm it prints `7`.
2. Restore the helper-shaped scheduler implementation.
3. Run the full scheduler matrix before removing the workaround.

Resolution evidence (2026-11-13): the retained reproducer printed `7` on both LLVM and QBE with Nox 2.1.98. Chronos does not immediately reintroduce the helper because the local-list implementation is correct and a refactor has no current product benefit.

## NXL-003 — local names matching imported module aliases resolve as modules

Status: original and qualified-import regression proofs pass on 2.2.70, 2.2.107 and 2.9.0 on LLVM/QBE.

Observed: 2026-11-10

Affected stage: name resolution/type checking

With `from clock import FakeClock`, a module-level local named `clock` followed by `clock.advance(...)` was resolved as the imported `clock` module. The compiler reported that module `clock` had no member `advance` instead of resolving the annotated local variable.

Chronos workaround: use noncolliding names such as `source_clock`, `event_clock`, `target`, `store`, and `engine` rather than `clock`, `job`, `registry`, or other imported module aliases.

Reproducer in the historical checkout: `proofs/limitations/module_alias_shadow.nox`. The current proof uses qualified imports consistently with the rest of the package. Mixing the old unqualified imports with today's qualified modules can produce a separate type mismatch.

```text
noxc check proofs/limitations/module_alias_shadow.nox -> UndefinedFunction: module 'clock' has no member named 'advance'/'now_utc'
noxc check --backend qbe proofs/limitations/module_alias_shadow.nox -> same errors
```

Nox 2.2.70 prints `1` on LLVM and QBE both for the original reproduction in the `f78c252` checkout and for the qualified-import regression in the current checkout.

Historical audit (2026-11-13, Nox 2.1.98): `noxc check` reported the same `UndefinedFunction` errors for `clock.advance` and `clock.now_utc`.

Nox 2.1.111 audit: still open with the same two `UndefinedFunction` errors.

Phase 6 reproduced the collision with a local `trigger: LocalCronPrototype` and a transitively imported `trigger` module. A call to `trigger.next_fire_at_or_after` was resolved as a module member. Renaming the local to `local_schedule` fixed the type check.

Nox 2.1.186 integration audit: still open. A flat Chronos/Nyx source overlay resolved Nyx locals named `errors` and `registry` as the Chronos module aliases, producing `module 'errors' has no member named 'append'` and `module 'registry' has no member named 'has'`. Moving Chronos under the qualified `chronos.*` namespace avoids these cross-library collisions without renaming framework locals.

## NXL-004 — pre-epoch `DateTime.to_epoch_ms()` did not complete

Status: resolved in Nox 2.1.98; Chronos nonnegative public range remains an explicit compatibility decision

Observed: 2026-11-10

Affected stage: runtime calendar conversion

`DateTime(1969, 12, 27, ...).to_epoch_ms()` did not complete on the installed toolchain. Positive epoch/calendar round trips completed on LLVM and QBE. Chronos therefore cannot safely advertise historical negative Unix timestamps. The source is retained as `proofs/limitations/pre_epoch_datetime.nox`; run it only under an external timeout until the runtime issue is fixed.

Chronos workaround: `UtcInstant` rejects values below Unix epoch `0`. Cron search and public timestamp APIs inherit this explicit range.

Fix verification:

1. Run bounded pre-epoch round trips around 1969-12-31 and earlier leap-year boundaries.
2. Verify identical finite results on LLVM and QBE.
3. Extend Chronos timestamp range only after regression tests cover conversion and cron traversal.

Resolution evidence (2026-11-13): the retained reproducer completed on LLVM and QBE with Nox 2.1.98 and printed `-432000000`. Chronos continues to reject negative `UtcInstant` values until a separate versioned range expansion includes calendar, trigger, and cron regression coverage.

## NXL-005 — omitted default optional argument fails across a module boundary

Status: retained importing consumer and the updated production factories pass on Nox 2.2.126 LLVM/QBE.

Observed: 2026-11-11

Affected stage: cross-module type checking

Adding a trailing `policy_config: JobPolicies | None = None` parameter to the exported `make_utc_job`, `make_monotonic_job`, and `make_fixed_delay_job` functions allowed `job.nox` itself to pass `noxc check`. Existing calls from test modules that omitted the new defaulted argument then failed with `TypeMismatch` for the generated factory argument on both the default and QBE checks.

Reproducer modules:

- `proofs/limitations/default_policy_factory.nox` — exported function; passes its own check.
- `proofs/limitations/default_policy_factory_consumer.nox` — omits the trailing default; fails.

```text
noxc check proofs/limitations/default_policy_factory.nox -> no type errors
noxc check proofs/limitations/default_policy_factory_consumer.nox -> TypeMismatch
noxc check --backend qbe proofs/limitations/default_policy_factory_consumer.nox -> TypeMismatch
```

Expected behavior: callers may omit a trailing parameter whose default is the literal `None`, as documented for Nox functions. Observed behavior: the default is not applied correctly for these exported factories, which also contain protocol-typed and closure-typed parameters.

The initial workaround used separate `make_*_with_policies` functions. They remain available for compatibility and delegate to the common factories.

Fix verification:

1. Reduce the failure to an exported function with a protocol parameter, closure parameter, and trailing optional class default.
2. Verify an importing module can omit the argument on LLVM and QBE.
3. Consider consolidating the companion factories only after the original call form remains source-compatible.

Historical audit (2026-11-13, Nox 2.1.98): the producer passed checking, while the importing consumer failed with `TypeMismatch` when it omitted the trailing optional argument.

Nox 2.1.111 audit: still open with the same cross-module `TypeMismatch`.

## NXL-006 — task cancellation cannot interrupt non-awaiting callback work

Status: documented cooperative capability reverified on 2.9.0 on LLVM/QBE.

Observed: 2026-11-09; reverified 2026-11-13 with Nox 2.1.111

Affected stage: hosted task runtime and shutdown/timeout design

`Task.cancel()` is cooperative. On 2.2.107 the awaiting worker in `proofs/concurrency_model.nox` raises `CancelledError`, while the pure loop still returns `49995000` on both backends. The separate `proofs/limitations/cooperative_checkpoint.nox` proof prints `cancelled at checkpoint` on both. The checkpoint API was introduced in 2.1.19. Nox 2.2.63 added wake-up for suspended receive and task-await paths. See [the 2.2.107 cancellation contract](https://github.com/mburakmmm/nox-lang/blob/v2.2.107/docs/language/concurrency.md#cancellation).

Nox 2.9.0 reproduces both outputs. A separate check passes an unfinished task blocked on an empty channel to `nox.tasks.with_timeout(task, 0)`. The call raises `TaskTimeoutError` and awaiting the original task raises `CancelledError` on both backends. The helper requests cooperative cancellation. [Nox task documentation](https://github.com/mburakmmm/nox-lang/blob/v2.9.0/docs/stdlib/tasks.md)

Chronos impact: an inline trusted handler cannot be interrupted safely. Chronos therefore offers no immediate callback cancellation or execution-timeout guarantee. `stop()` lets the active inline callback finish and prevents every later callback from starting.

This is not treated as a correctness bug in documented cooperative cancellation. It is tracked because a future Nox isolation or hard-cancellation primitive would enable a distinct executor with enforceable timeout semantics.

Fix/capability verification:

1. Provide an explicitly isolated execution primitive whose termination does not corrupt the host runtime or shared state.
2. Demonstrate bounded termination of non-awaiting work on LLVM and QBE.
3. Keep cooperative `Task.cancel()` semantics distinct from hard isolation in Nox documentation and types.
4. Add a separate Chronos executor only after handler ownership, cleanup, and result propagation pass integration tests.

## NXL-007 — a package cannot use one internal import form in both its own project and a consumer

Status: resolved in Nox 2.2.114 and verified on 2.2.126 LLVM/QBE. CI exercises both canonical and renamed aliases.

Observed: 2026-11-13 with Nox 2.1.111 on macOS arm64

Affected stage: project/package module resolution

Nox packages are documented to import their own modules through the package's manifest name. For example, a Chronos module should use `from chronos.time import UtcInstant`. This works when Chronos is loaded as a dependency because the resolver reads the dependency's `nox.json.name` and strips that first segment.

On Nox 2.1.111 the same source did not resolve when checked from the Chronos project itself. The top-level resolver searched `<project>/chronos/time.nox` instead of `<project>/time.nox`. The retained reproducer is `proofs/limitations/package_self_import.nox`:

```text
noxc check proofs/limitations/package_self_import.nox
-> import: unknown alias, or project file not found
```

Using an unqualified internal import such as `from time import UtcInstant` makes the source checkout compile, but it is not a safe package workaround. When the module is loaded through a dependency alias, that unqualified import is resolved against the consumer's project root. It either fails when the consumer has no matching file or can bind to unrelated consumer code.

Previous Chronos impact: the v0.5.0 release is source-checkout-only. The current development line uses package-qualified imports and verifies Git dependency consumption under `chronos` and `schedulelib`.

The installed 2.2.87 compiler also passed the canonical cron and scheduler consumers on LLVM/QBE. The alternate `schedulelib` alias again produced `DuplicateDefinition: protocol already defined: Clock` on LLVM.

The 2.2.107 audit reproduced the error with the full Chronos scheduler consumer and with [a two-module fixture](scripts/reproduce_package_alias.py). In the minimal case `engine.nox` imports `Clock` through the package's own name, and the consumer imports `Clock` and the engine through its chosen alias. The canonical alias prints `7`. A renamed alias reports a duplicate protocol at line 1 on both backends. A fix should make both names resolve to the same module identity and produce `7` for each alias/backend combination.

Nox 2.1.186 audit (2026-11-16): still open. `noxc check proofs/limitations/package_self_import.nox` reports the same unknown-alias/project-file error on LLVM and QBE checks. Optional framework verification therefore uses a documented temporary `chronos.*` source overlay and is not counted as package-consumer evidence.

Fix verification:

1. Bind the current project's own `nox.json.name` to its project root during recursive import resolution, using the same own-name rule already applied inside dependencies.
2. Convert Chronos internal imports to `chronos.*`.
3. Run the complete Chronos matrix from the repository root.
4. Fetch Chronos into a separate consumer under both the `chronos` alias and a deliberately different alias; compile and run the public cron and scheduler examples in both cases.

## NXL-008 — module visibility cannot enforce a public API allowlist

Status: opt-in `__all__` verified for `handler_registry` and `persistent_scheduler` on Nox 2.2.126 LLVM/QBE.

Observed: 2026-11-16 with Nox 2.1.111 and 2.1.186 on macOS arm64

Affected stage: language/module API design

In the 2.1.x baseline, all top-level module names were importable and a leading underscore was only a convention.

The retained producer/consumer proof imports a leading-underscore class and function from another module and prints `7` then `9` on LLVM and QBE:

- `proofs/limitations/module_visibility_source.nox`
- `proofs/limitations/module_visibility_consumer.nox`

Chronos uses `__all__` in `handler_registry` to enforce its export list. Modules without an export list keep the legacy behavior, and the documented allowlist defines their supported surface.

Chronos workaround: `docs/api.md` is the authoritative allowlist, leading underscores mark helper functions, and the API documentation explicitly labels Experimental and Internal names. Tests and benchmarks may import Internal names only when their purpose requires implementation-level verification; doing so does not promote those names to public API.

Nox introduced `__all__` in 2.2.5 and extended the feature in 2.2.63. The historical visibility limitation is resolved for modules that declare an export list.

Fix/capability verification:

1. Add a documented module export allowlist or access-control mechanism with a clear migration path.
2. Confirm the retained consumer is rejected when it imports both Internal names.
3. Apply the mechanism to Chronos modules and verify the supported imports on LLVM and QBE.
4. Keep reflection, diagnostics, and package consumers consistent with the same visibility rule.

## NXL-009 — SQLite text reads truncate at embedded NUL

Status: fixed upstream in 2.2.63 and reverified on 2.9.0 on LLVM/QBE.

The retained `proofs/persistence/sqlite_transaction_probe.nox` queries `CAST(X'610062' AS TEXT)` and the length of the same three-byte blob. Before the fix, the runtime shim copied only the NUL-terminated span, so `Row.get_str(0)` returned `a`. The updated proof prints `3 0 3` for the Nox byte length, byte at index 1 and SQLite blob length.

To exercise the 2.5.0 binding fix, read that same string into Nox, bind it using `Statement.bind_str` in a prepared `INSERT`, then select the stored text and its `hex()` representation. Nox 2.9.0 prints `3 0 610062` on both backends, confirming that the value survives both binding and reading.

Chronos rejects NUL on writes and checks text type, byte length and embedded NUL in the SQLite projection before transferring rows to Nox. The workaround adds SQL checks for each text field.

To verify a runtime fix, check that the driver returns all three bytes on both backends, or reports a documented explicit error for unsupported text. Keep Chronos's corruption regression, since embedded NUL remains outside its store format.

## NXL-010 — closures capturing a list parameter fail during code generation

Status: retained reproducer passes on 2.2.70 and 2.2.107 LLVM/QBE.

`proofs/limitations/list_parameter_closure.nox` returns a closure that captures and appends to a `list[str]` parameter. On the original baseline, `noxc check` passed but both code generators rejected the program with the generic unsupported-construct diagnostic.

Chronos uses a class instance to hold captured test state. Verify a fix by running the retained reproducer on both backends and checking that it prints `recorded`.

## NXL-011 — return-path checking treats a literal `while True` as fall-through

Status: resolved in 2.8.1 and verified on 2.9.0 with LLVM and QBE. Originally reproduced with Nox 2.2.126 and 2.2.174 on macOS arm64 at type checking. Save this program as `loop_return.nox` and run `noxc run --backend llvm loop_return.nox` and `noxc run --backend qbe loop_return.nox`.

```nox
def value() -> int:
    while True:
        return 7

print(value())
```

The earlier checks reported `MissingReturn`, including the equivalent `async def` with a spawned caller. Nox 2.9.0 prints `7` on both backends. The worker still exits its loop on a stop command and shuts down the scheduler before returning.

## NXL-012 — optional callable aliases cannot be called after a `None` guard

Status: resolved in 2.8.1 and verified on 2.9.0 with LLVM and QBE. Originally reproduced on 2.2.126 and 2.2.174, macOS arm64, during parsing and type checking.

Save this program as `optional_callable.nox` and run `noxc check --backend llvm optional_callable.nox` and `noxc check --backend qbe optional_callable.nox`.

```nox
type StopCheck = () -> bool

def run(check: StopCheck | None) -> bool:
    if check is None:
        return False
    return check()
```

The original checks reported `TypeMismatch` with `'check' is not a function and cannot be called`. The control using `StopCheck` without `| None` passed. The inline form `(() -> bool) | None` failed at the `|` token with `expected '->'`.

Both forms pass on 2.9.0 with `None` and a predicate that returns `True`. Manual `tick()` omits the optional predicate, and worker ticks still check for stop before dispatch and after recording a callback outcome.

## NXL-013 — `release` is reserved as a class method name

Status: resolved in 2.8.1 and verified on 2.9.0 with LLVM and QBE. Originally reproduced on 2.2.126 and 2.2.174, macOS arm64, during type checking.

Save this program as `release_method.nox` and run `noxc check --backend llvm release_method.nox` and `noxc check --backend qbe release_method.nox`.

```nox
class Slot:
    def release(self) -> None:
        pass
```

The earlier compiler reported `DuplicateDefinition` for the generated `Slot_release` name. Renaming the method to `finish` passed. On 2.9.0, the combined proof instantiates `Slot`, calls its `release()` method and exits successfully after also using the object through its concrete and protocol types.

## NXL-014 — async task parameters reject direct callable types

Status: resolved in 2.8.1 and verified on 2.9.0 with LLVM and QBE. Originally reproduced on 2.2.126 and 2.2.174, macOS arm64, during type checking before argument packing.

Save as `direct_factory.nox` and run `noxc check --backend llvm direct_factory.nox` and `noxc check --backend qbe direct_factory.nox`.

```nox
def make() -> int:
    return 7

async def work(factory: () -> int) -> int:
    return factory()

task: Task[int] = spawn work(make)
print(await task)
```

The original checks reported `TypeMismatch` and identified `factory` as an unsupported packed parameter type. A hosted class with a callable field passed. The direct program prints `7` on 2.9.0 on both backends. Chronos now passes the factory directly. The background API proof exercises factories with captured channels, successful setup and redacted startup failure.

## NXL-015 — `__all__` rejects protocol names

Status: resolved in 2.8.1 and verified on 2.9.0 with LLVM and QBE. Originally reproduced on 2.2.126 and 2.2.174, macOS arm64, while checking the importing module.

In a package named `probe` with `main.nox` as the entry, use the following `api.nox`:

```nox
__all__: list[str] = ["Hook"]

protocol Hook:
    def check(self) -> bool:
        pass
```

Put `from probe.api import Hook` in `main.nox`. Run `noxc check --backend llvm main.nox` and `noxc check --backend qbe main.nox`. Earlier checks reported `UndefinedFunction` and stated that `Hook` was not a defined function or class. Both now accept the listed protocol and reject a second protocol omitted from `__all__`. The combined proof also dispatches a method through the exported protocol on both backends.

## New entry template

Every new limitation should record:

- a stable `NXL-###` identifier and status;
- compiler version, platform, backend, and failing stage;
- the smallest reliable reproducer or why minimization is incomplete;
- expected and observed behavior;
- the Chronos workaround and its cost;
- exact verification steps required before removing the workaround.
