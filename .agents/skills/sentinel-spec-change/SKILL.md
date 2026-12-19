---
name: sentinel-spec-change
description: Use when editing Sentinel service objectives, monitoring, alerting, readiness, event, or architecture specifications.
---

# Sentinel spec change

Read [the engineering guide](../../../docs/engineering-guide.md) and the four [`specs/`](../../../specs/) documents.

## Checklist

1. Confirm the change belongs to service objectives, alerting, or readiness.
2. Preserve requirement IDs and update dependent interfaces/events and architecture.
3. For each metric or alert, state its service scope, measurement window/source, meaning, and ownership when known.
4. Mark thresholds, escalation routes, and schedules as proposed or unresolved unless an approved source confirms them.
5. Check Markdown links and run `git diff --check`. No executable monitor or alert service exists in this repository.

