# Time zones

The core cron parser, calendar conversions and UTC triggers use UTC. Logs and examples label UTC calendar times explicitly.

The experimental persistent scheduler accepts an application-generated, version-pinned IANA provider for zoned cron. The application selects a case-sensitive zone name, coverage window and fold policy. Repeated local times can run at the first, last, both or neither UTC occurrence. Nonexistent local times are skipped. Chronos always uses the configured zone and ruleset version.

Use the provider guide to generate data, run an example, and migrate or resume a persisted schedule when its ruleset changes or its coverage ends. [IANA provider and DST policy](timezone-design.md)
