# Chronos roadmap

Chronos `1.0.0` defines the first stable core API. The Phase 6 IANA and SQLite changes passed independent architecture and security review after the provider-failure fix. [Review record](security.md#independent-review-result)

## 1.0 release

1. The stable contract for UTC and monotonic time, triggers, jobs, policies, events, and application-driven scheduling is frozen for 1.0. The API contract runs in an external Git consumer under canonical and renamed aliases. [Stable API](api.md#stable-surface-for-10)
2. The optional persistence and IANA contracts run against the fetched package. Optional adapters remain Experimental for 1.0. The [release notes](release-1.0.0.md) record the limits and upgrade path.
3. The candidate and tagged release commit passed clean verification on Linux x64 and arm64, macOS arm64, and Windows x64. [Release CI](https://github.com/mburakmmm/chronos/actions/runs/46946050875)
4. The source release was published on 2026-12-02 after maintainer approval. [Chronos 1.0.0](https://github.com/mburakmmm/chronos/releases/tag/v1.0.0)

The [development checklist](../todo.md#phase-7--chronos-100-stabil-sürüm) tracks the individual gates.

## Independent future work

The unreleased background worker combines single-task ownership, deadline recomputation, bounded commands and cooperative stop. It supports hosted UTC one-shots and monotonic delays through an experimental API. [Background API and examples](api.md#chronosbackground--experimental-unreleased)

PostgreSQL and distributed coordination require separate approval.
