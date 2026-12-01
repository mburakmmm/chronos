# Chronos roadmap

Chronos is preparing its first stable API. The active development version is `0.6.0-dev`. The Phase 6 IANA and SQLite changes passed independent architecture and security review after the provider-failure fix. [Review record](security.md#independent-review-result)

## 1.0 preparation

1. Review the proposed stable contract for UTC and monotonic time, triggers, jobs, policies, events, and application-driven scheduling. The API contract now runs in an external Git consumer. Verify remaining name and behavior coverage before freezing the surface. [Proposed stable API](api.md#proposed-stable-surface-for-10)
2. Review optional persistence, IANA providers, and framework integration APIs separately for stability. Update the public API list and migration guide with the resulting guarantees.
3. Build a release candidate and run the complete verification matrix on Linux x64 and arm64, macOS arm64, and Windows x64. Record optional SQLite and framework results, documented limits, and security and resource checks.
4. Publish the release after explicit maintainer approval.

The [development checklist](../todo.md#phase-7--chronos-100-stabil-sürüm) tracks the individual gates.

## Independent future work

Background execution requires its own ownership, shutdown and cancellation verification. PostgreSQL and distributed coordination require separate approval. The core scheduler remains application-driven.
