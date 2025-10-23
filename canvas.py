import os
import re
from ics import Calendar
import requests
from datetime import datetime
import pytz  # pip install pytz


def get_canvas_assignments():
    """
    Fetch assignments from the Canvas .ics feed and return upcoming events.
    - Converts normal UTC times to Central (America/Chicago).
    - If Canvas encodes 00:00 UTC (the "midnight bug"), sets time to 11:59 PM
      on the same calendar date instead of shifting backward.
    - Cleans event titles by removing [COURSE CODE] and extracts the course name.
    """
    ics_url = os.getenv("CANVAS_ICS_URL")
    if not ics_url:
        raise ValueError("Missing CANVAS_ICS_URL in .env")

    res = requests.get(ics_url)
    res.raise_for_status()
    calendar = Calendar(res.text)

    central = pytz.timezone("America/Chicago")
    now = datetime.now(central)
    assignments = []

    for event in calendar.events:
        if not event.begin:
            continue

        raw_dt = event.begin.datetime
        print(f"[DEBUG] {event.name} | raw={event.begin} | tzinfo={raw_dt.tzinfo}")

        # Normalize to timezone-aware UTC datetime
        if raw_dt.tzinfo is None:
            dt_utc = pytz.utc.localize(raw_dt)
        else:
            dt_utc = raw_dt.astimezone(pytz.utc)

        # Fix the Canvas midnight bug
        if dt_utc.hour == 0 and dt_utc.minute == 0 and dt_utc.second == 0:
            fixed_local = central.localize(
                datetime(dt_utc.year, dt_utc.month, dt_utc.day, 23, 59)
            )
            event_time_local = fixed_local
        else:
            # Normal UTC → Central conversion
            event_time_local = dt_utc.astimezone(central)

        # Only keep events today or later
        if event_time_local.date() >= now.date():
            # Extract [CLASS CODE] from the event name if present
            match = re.search(r"\[(.*?)\]", event.name)
            if match:
                course = match.group(1)
                clean_title = re.sub(r"\s*\[.*?\]", "", event.name).strip()
            else:
                course = "Unknown"
                clean_title = event.name.strip()

            assignments.append({
                "title": clean_title,
                "due": event_time_local.isoformat(),
                "course": course
            })

            print(f"[OK] {clean_title} ({course}) -> {event_time_local.isoformat()}")

    print(f"[INFO] Found {len(assignments)} upcoming assignments.")
    return assignments
