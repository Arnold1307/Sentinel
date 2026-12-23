"""Bereitschaftsplan als Datei: Wer ist jetzt dran, und wer nach 15 Minuten?"""

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import yaml

DAYS = ("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN")


@dataclass(frozen=True)
class Override:
    member: str
    start: date
    end: date
    replacement: str


@dataclass(frozen=True)
class Plan:
    team: str
    zone: ZoneInfo
    start: date
    handover: time
    members: list[str]
    lead: str
    overrides: list[Override]
    steps: list[tuple[int, str]]

    def _shift(self, moment: datetime) -> tuple[int, date]:
        local = moment.astimezone(self.zone)
        # Lokale Kalendertage zählen, damit die Zeitumstellung die Übergabe nicht verschiebt.
        days = (local.date() - self.start).days - (local.timetz().replace(tzinfo=None) < self.handover)
        return days // 7, local.date()

    def member(self, moment: datetime, offset: int = 0) -> str:
        shift, day = self._shift(moment)
        person = self.members[(shift + offset) % len(self.members)]
        for item in self.overrides:
            if item.member == person and item.start <= day <= item.end:
                return item.replacement
        return person

    def chain(self, moment: datetime) -> list[tuple[int, str]]:
        """Alle Stufen mit Person. Niemand steht zweimal in der Kette, solange es andere gibt."""
        result: list[tuple[int, str]] = []
        for minutes, role in self.steps:
            if role == "team_lead":
                person = self.lead
            else:
                used = {name for _, name in result}
                offsets = range(1 if role == "next_in_rotation" else 0, len(self.members) + 1)
                options = [self.member(moment, offset) for offset in offsets]
                person = next((p for p in options if p not in used), options[0])
            result.append((minutes, person))
        return result


def load(path: Path) -> Plan:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    try:
        rotation = data["rotation"]
        day, clock = rotation["handover"].split()
        start = rotation["start"]
        plan = Plan(
            data["team"], ZoneInfo(data["timezone"]), start, time.fromisoformat(clock), data["members"],
            data["team_lead"],
            [Override(o["member"], o["from"], o["to"], o["replaced_by"]) for o in data.get("overrides") or []],
            [(s["after_min"], s["notify"]) for s in data["escalation"]])
    except (KeyError, TypeError, AttributeError, ValueError, ZoneInfoNotFoundError) as error:
        raise ValueError(f"{path}: Bereitschaftsplan unvollständig ({error})") from error
    if DAYS.index(day) != start.weekday():
        raise ValueError(f"{path}: rotation.start {start} ist kein {day}")
    return plan


def problems(plan: Plan, today: date) -> list[str]:
    found = []
    if len(plan.members) < 2:
        found.append("nur eine Person im Plan, es gibt keine Vertretung")
    known = {*plan.members, plan.lead}
    for item in plan.overrides:
        if item.member not in plan.members:
            found.append(f"Vertretung für {item.member}, die Person ist nicht im Plan")
        if item.replacement not in known:
            found.append(f"{item.replacement} vertritt, ist aber dem Team nicht bekannt")
        if item.end < item.start:
            found.append(f"Vertretung für {item.member} endet vor dem Anfang")
        if any(o.member == item.replacement and o.start <= item.end and item.start <= o.end for o in plan.overrides):
            found.append(f"{item.replacement} vertritt {item.member}, ist in der Zeit aber selbst abwesend")
    minutes = [step[0] for step in plan.steps]
    if minutes[:1] != [0] or minutes != sorted(set(minutes)):
        found.append("Eskalation muss bei 0 Minuten beginnen und aufsteigen")
    noon = datetime.combine(today, time(12), plan.zone)
    weeks = [plan.member(noon + timedelta(weeks=n)) for n in range(5)]
    for n, person in enumerate(weeks[:-1]):
        if person == weeks[n + 1]:
            found.append(f"{person} hat zwei Wochen hintereinander Bereitschaft ab {(noon + timedelta(weeks=n)).date()}")
    return found
