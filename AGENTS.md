# Agent instructions

Read [the engineering guide](docs/engineering-guide.md) and all four Sentinel specifications before editing.

- Code lives in `src/sentinel/`, tests in `tests/`. The specs describe a wider target; the README section "Grenzen" lists what is missing. Keep it truthful.
- Preserve traceability across requirements, events/interfaces, and architecture.
- Make metric, time window, service scope, ownership, and alert semantics explicit where specified.
- Do not add real on-call details or invented production thresholds.
- Run `pytest`, `python demo/run_demo.py` and `git diff --check`; validate Markdown links.

Use the [Sentinel spec-change skill](.agents/skills/sentinel-spec-change/SKILL.md) and [read-only reviewer](.agents/agents/sentinel-spec-reviewer.md).
