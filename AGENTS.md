# Agent instructions

Read [the engineering guide](docs/engineering-guide.md) and all four Sentinel specifications before editing.

- Code lives in `src/sentinel/`, tests in `tests/`. The specs describe a wider target; the README section "Grenzen" lists what is missing. Keep it truthful.
- Preserve traceability across requirements, events/interfaces, and architecture.
- Make metric, time window, service scope, ownership, and alert semantics explicit where specified.
- Do not add real on-call details or invented production thresholds.
- Run `pytest`, `python demo/run_demo.py` and `git diff --check`; validate Markdown links.

Use the [Sentinel spec-change skill](.agents/skills/sentinel-spec-change/SKILL.md) and [read-only reviewer](.agents/agents/sentinel-spec-reviewer.md).

## Agents and skills for this code

Read the matching file before you start; Claude Code loads them by itself.

| File | Use for |
|---|---|
| [`sentinel-slo`](.claude/skills/sentinel-slo/SKILL.md) | Skill: Service-Ziel (SLO) anlegen oder ändern |
| [`sentinel-bereitschaft`](.claude/skills/sentinel-bereitschaft/SKILL.md) | Skill: Bereitschaftsplan prüfen oder ändern |
| [`sentinel-alarm-reviewer`](.claude/agents/sentinel-alarm-reviewer.md) | Agent: Prüft SLOs, Alarmregeln, Fehlerbudget und Bereitschaftspläne auf blinde Flecken und unnötige Alarme |
