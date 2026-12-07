"""Read the reservations Google Calendar (iCal) and write the booked nights to calendario.json.

Only dates leave the calendar: event titles, descriptions and guests are never written.

Rules for an event:
- With times (e.g. 15/01 14h to 18/01 11h): nights from the start date up to the end date
  (the end date is the check-out day, so its night stays free).
- All day (e.g. 15/01 to 17/01): every day in the event is a booked night; check-out is the day after.
Cancelled events and events marked as "free" (TRANSP:TRANSPARENT) are ignored.
"""
import json
import os
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

LOCAL = ZoneInfo("America/Sao_Paulo")
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "calendario.json"


def unfold(text):
    lines = []
    for raw in text.replace("\r\n", "\n").split("\n"):
        if raw.startswith((" ", "\t")) and lines:
            lines[-1] += raw[1:]
        else:
            lines.append(raw)
    return lines


def parse_dt(name_params, value):
    """Return (date, is_all_day) in local (Brazil) time."""
    params = dict(p.split("=", 1) for p in name_params.split(";")[1:] if "=" in p)
    value = value.strip()
    if params.get("VALUE") == "DATE" or len(value) == 8:
        return datetime.strptime(value, "%Y%m%d").date(), True
    if value.endswith("Z"):
        dt = datetime.strptime(value, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    else:
        tz = ZoneInfo(params["TZID"]) if "TZID" in params else LOCAL
        dt = datetime.strptime(value, "%Y%m%dT%H%M%S").replace(tzinfo=tz)
    return dt.astimezone(LOCAL).date(), False


def events(ics_text):
    current = None
    for line in unfold(ics_text):
        if line == "BEGIN:VEVENT":
            current = {}
        elif line == "END:VEVENT":
            if current is not None:
                yield current
            current = None
        elif current is not None and ":" in line:
            name_params, value = line.split(":", 1)
            current[name_params.split(";")[0].upper()] = (name_params, value)


def booked_ranges(ics_text):
    ranges = []
    for ev in events(ics_text):
        if ev.get("STATUS", ("", ""))[1].strip().upper() == "CANCELLED":
            continue
        if ev.get("TRANSP", ("", ""))[1].strip().upper() == "TRANSPARENT":
            continue
        if "DTSTART" not in ev:
            continue
        start, all_day = parse_dt(*ev["DTSTART"])
        if "DTEND" in ev:
            end, _ = parse_dt(*ev["DTEND"])
        else:
            end = start + timedelta(days=1)
        if end <= start:  # same-day timed event: blocks that night
            end = start + timedelta(days=1)
        ranges.append((start, end))
    return merge(ranges)


def merge(ranges):
    out = []
    for s, e in sorted(ranges):
        if out and s <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def main():
    url = os.environ.get("GCAL_ICS_URL", "").strip()
    if not url:
        print("Sem GCAL_ICS_URL: nada a sincronizar.")
        return 0
    req = urllib.request.Request(url, headers={"User-Agent": "calendario-sync"})
    with urllib.request.urlopen(req, timeout=30) as r:
        ics = r.read().decode("utf-8")
    if "BEGIN:VCALENDAR" not in ics:
        print("ERRO: o link não devolveu uma agenda iCal.")
        return 1

    today = datetime.now(LOCAL).date()
    ranges = [(s, e) for s, e in booked_ranges(ics) if e > today]
    data = json.loads(DATA.read_text(encoding="utf-8"))
    data["ocupadas"] = [{"inicio": s.isoformat(), "fim": e.isoformat()} for s, e in ranges]
    data["atualizado_em"] = today.isoformat()
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(ranges)} período(s) ocupado(s) a partir de hoje.")
    for s, e in ranges:
        print(f"  {s:%d/%m/%Y} a {e:%d/%m/%Y}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
