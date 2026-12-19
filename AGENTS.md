# Agent instructions

Read [the engineering guide](docs/engineering-guide.md) and all four Sentinel specifications before editing.

- Treat SLOs, alert routes, dashboards, and on-call arrangements as proposed until implementation is evidenced.
- Preserve traceability across requirements, events/interfaces, and architecture.
- Make metric, time window, service scope, ownership, and alert semantics explicit where specified.
- Do not add real on-call details or invented production thresholds.
- Check links and run `git diff --check`; do not claim runtime tests.

Use the [Sentinel spec-change skill](.agents/skills/sentinel-spec-change/SKILL.md) and [read-only reviewer](.agents/agents/sentinel-spec-reviewer.md).

