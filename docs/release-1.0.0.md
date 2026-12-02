# Chronos 1.0.0 release notes

Chronos `1.0.0` is the first stable source release. Install the Git package with `ref` set to `v1.0.0` and commit the resulting `nox.lock` to pin the resolved revision. [Installation instructions](../README.md#quick-start)

## What's included

- The [Stable core API](api.md#stable-surface-for-10) covers application-driven scheduling, UTC and monotonic time, one-shot and interval triggers, five-field UTC cron, bounded policies and lifecycle events. Stable signatures and documented behavior are covered by SemVer starting at 1.0.
- Nox consumers can fetch Chronos using its canonical package name or a manifest alias. Both paths run the API contract and examples on LLVM and QBE. [Installation and integration verification](integrations.md)
- Optional SQLite and IANA APIs remain Experimental. The fetched-package contract verifies UTC one-shot and cron dispatch, a Berlin fold across SQLite reopen, version-checked ruleset migration and outcome visibility by revision. [Persistence semantics](persistence.md) · [IANA provider](timezone-design.md)

## Upgrading from 0.5.0

Use Nox 2.2.126 and update source imports to `chronos.*`, or use your dependency alias in consumer applications. The common job factories accept optional policies. Read `Job.last_completion_utc_ms` as an optional timestamp. The existing SQLite schema v2 records remain readable. Zoned cron requires an explicit, version-pinned provider. [Migration guide](migration-guide.md)

## Verification

The source candidate `b77f05c` passed clean local verification on macOS arm64 with Nox 2.2.126. LLVM and QBE each passed 21 test programs, 17 examples and 16 runtime proofs. Both backends type-checked 22 freestanding modules and 3 benchmarks. The fetched package, Nyx/Aether integrations, SQLite restart and credential isolation, and IANA generator checks also passed. [Compatibility matrix](compatibility.md)

The GitHub installation path was checked against `v1.0.0`. With the README dependency entry, `noxc fetch` wrote `2e90c87f83b90c4ecd34cb8b7da1fbf3b7e15212` to `nox.lock`. Copy `examples/poll.nox` to the consuming project's `main.nox` and run `noxc run --backend llvm main.nox` and `noxc run --backend qbe main.nox`. Both the `chronos` alias and the `schedulelib` alias, with matching imports, ran the example on both backends. [Installation instructions](../README.md#quick-start)

All six CI jobs passed for the release commit `2e90c87` on 2026-12-02. The four platform jobs ran LLVM and QBE on Linux x64 and arm64, macOS arm64 and Windows x64. The other jobs verified framework integrations and the optional SQLite/IANA paths. The hosted SQLite job requires a system SQLite library. [Release CI run](https://github.com/mburakmmm/chronos/actions/runs/46946050875) · [GitHub Release](https://github.com/mburakmmm/chronos/releases/tag/v1.0.0)

```sh
noxc test tests
python3 scripts/verify.py
python3 scripts/verify_integrations.py
python3 scripts/verify_persistence.py
python3 scripts/verify_integrations.py --persistence-consumer
python3 -B scripts/test_timezone_generator.py
```

## Known limits

- The application owns polling and shutdown. Handlers run inline. Nox task cancellation is cooperative, so Chronos provides no forceful callback interruption or in-process execution timeout.
- Core calendar triggers operate on nonnegative UTC epoch milliseconds. IANA cron requires an explicit provider and has bounded coverage. The clock and calendar model gives no leap-second guarantee.
- SQLite dispatch is single-owner. The cursor commits before the callback starts, and a process interruption between those actions can lose the invocation. Stored outcomes use a separate commit. The verified restart model applies to process exits.
- There is no built-in background worker, shared-store dispatch, distributed coordination, persistent monotonic scheduling or exactly-once side effect guarantee.
- macOS x64, Windows arm64, and other platforms outside the matrix remain unverified. Hosted SQLite execution is verified separately on Linux x64 and macOS arm64. Nox-specific language and runtime observations have their own ledger. [Compatibility matrix](compatibility.md) · [Nox limitations](../NOX_LIMITATIONS.md)
