# Chronos roadmap

Chronos is preparing its first stable API. The active development version is `0.6.0-dev`. The Phase 6 IANA and SQLite changes passed independent architecture and security review after the provider-failure fix. [Review record](security.md#independent-review-result)

## 1.0 preparation

1. Define the minimal stable contract for UTC and monotonic time, triggers, jobs, policies, and application-driven scheduling. Verify each proposed stable name and behavior with a consumer test and a runnable example.
2. Review optional persistence, IANA providers, and framework integration APIs separately for stability. Update the public API list and migration guide with the resulting guarantees.
3. Build a release candidate and run the complete verification matrix on Linux x64 and arm64, macOS arm64, and Windows x64. Record optional SQLite and framework results, documented limits, and security and resource checks.
4. Publish the release after explicit maintainer approval.

The [development checklist](../todo.md#phase-7--chronos-100-stabil-sürüm) tracks the individual gates.

## Independent future work

Background execution requires its own ownership, shutdown and cancellation verification. PostgreSQL and distributed coordination require separate approval. The core scheduler remains application-driven.
