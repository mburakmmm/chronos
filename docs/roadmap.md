# Chronos roadmap

Chronos is preparing its first stable API. The active development version is `0.6.0-dev`. The Phase 6 IANA and SQLite changes passed independent architecture and security review after the provider-failure fix. [Review record](security.md#independent-review-result)

## 1.0 preparation

1. The stable contract for UTC and monotonic time, triggers, jobs, policies, events, and application-driven scheduling is frozen for 1.0. The API contract runs in an external Git consumer under canonical and renamed aliases. [Stable API](api.md#stable-surface-for-10)
2. The optional persistence and IANA contracts now run against the fetched package. Optional adapters remain Experimental for 1.0. The [release notes draft](release-1.0.0.md) records the limits and upgrade path.
3. Build a release candidate and run the complete verification matrix on Linux x64 and arm64, macOS arm64, and Windows x64. Record optional SQLite and framework results, documented limits, and security and resource checks.
4. Publish the release after explicit maintainer approval.

The [development checklist](../todo.md#phase-7--chronos-100-stabil-sürüm) tracks the individual gates.

## Independent future work

Background execution requires its own ownership, shutdown and cancellation verification. PostgreSQL and distributed coordination require separate approval. The core scheduler remains application-driven.
