# Chronos 1.0.0 release notes draft

The source candidate manifest is `1.0.0-rc.1`. Public release requires maintainer approval and the candidate's cross-platform verification record. [Release roadmap](roadmap.md)

## What's included

- The [Stable core API](api.md#stable-surface-for-10) covers application-driven scheduling, UTC and monotonic time, one-shot and interval triggers, five-field UTC cron, bounded policies and lifecycle events. Stable signatures and documented behavior are covered by SemVer starting at 1.0.
- Nox consumers can fetch Chronos using its canonical package name or a manifest alias. Both paths run the API contract and examples on LLVM and QBE. [Installation and integration verification](integrations.md)
- Optional SQLite and IANA APIs remain Experimental. The fetched-package contract verifies UTC one-shot and cron dispatch, a Berlin fold across SQLite reopen, version-checked ruleset migration and outcome visibility by revision. [Persistence semantics](persistence.md) · [IANA provider](timezone-design.md)

## Upgrading from 0.5.0

Use Nox 2.2.126 and update source imports to `chronos.*`, or use your dependency alias in consumer applications. The common job factories accept optional policies. Read `Job.last_completion_utc_ms` as an optional timestamp. The existing SQLite schema v2 records remain readable. Zoned cron requires an explicit, version-pinned provider. [Migration guide](migration-guide.md)

## Verification

The verification target is Nox 2.2.126 with LLVM and QBE on Linux x64 and arm64, macOS arm64 and Windows x64. The hosted SQLite job requires a system SQLite library. Freestanding verification covers type-checking the clock-independent modules. Record the final candidate commit and CI run before publication. [Compatibility matrix](compatibility.md)

```sh
python3 scripts/verify.py
python3 scripts/verify_integrations.py
python3 scripts/verify_persistence.py
python3 scripts/verify_integrations.py --persistence-consumer
```

## Known limits

- The application owns polling and shutdown. Handlers run inline. Nox task cancellation is cooperative, so Chronos provides no forceful callback interruption or in-process execution timeout.
- Core calendar triggers operate on nonnegative UTC epoch milliseconds. IANA cron requires an explicit provider and has bounded coverage. The clock and calendar model gives no leap-second guarantee.
- SQLite dispatch is single-owner. The cursor commits before the callback starts, and a process interruption between those actions can lose the invocation. Stored outcomes use a separate commit. The verified restart model applies to process exits.
- There is no built-in background worker, shared-store dispatch, distributed coordination, persistent monotonic scheduling or exactly-once side effect guarantee.
- macOS x64, Windows arm64, and other platforms outside the matrix remain unverified. Hosted SQLite execution is verified separately on Linux x64 and macOS arm64. Nox-specific language and runtime observations have their own ledger. [Compatibility matrix](compatibility.md) · [Nox limitations](../NOX_LIMITATIONS.md)
