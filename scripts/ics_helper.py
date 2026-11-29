#!/usr/bin/env python3
"""Gerador de eventos iCalendar (.ics RFC 5545) como fallback offline para audiências e prazos."""

from __future__ import annotations

import argparse
import datetime as dt
import os
import sys
import uuid
from pathlib import Path


def generate_ics(summary: str, start_iso: str, duration_min: int = 60, location: str = "", description: str = "", out_path: str = "") -> Path:
    start_dt = dt.datetime.fromisoformat(start_iso)
    end_dt = start_dt + dt.timedelta(minutes=duration_min)
    uid = f"{uuid.uuid4()}@tedjus-ecosystem"
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    def _fmt(val: dt.datetime) -> str:
        return val.strftime("%Y%m%dT%H%M%S")

    def _esc(text: str) -> str:
        return (text or "").replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")

    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Ted JUS Ecosystem//Agenda Juridica//PT-BR",
        "BEGIN:VEVENT",
        f"UID:{uid}",
        f"DTSTAMP:{stamp}",
        f"DTSTART:{_fmt(start_dt)}",
        f"DTEND:{_fmt(end_dt)}",
        f"SUMMARY:{_esc(summary)}",
        f"LOCATION:{_esc(location)}",
        f"DESCRIPTION:{_esc(description)}",
        "END:VEVENT",
        "END:VCALENDAR",
    ]
    if not out_path:
        base = Path(os.environ.get("TEDJUS_DATA_DIR") or Path.home() / ".ted-jus-ecosystem" / "data") / "calendar"
        base.mkdir(parents=True, exist_ok=True)
        out = base / f"evento-{start_dt.strftime('%Y%m%d-%H%M')}.ics"
    else:
        out = Path(out_path)
        out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\r\n".join(lines) + "\r\n", encoding="utf-8")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Gerador .ics para audiências e prazos")
    parser.add_argument("--summary", required=True)
    parser.add_argument("--start", required=True, help="YYYY-MM-DDTHH:MM:SS")
    parser.add_argument("--minutes", type=int, default=60)
    parser.add_argument("--location", default="")
    parser.add_argument("--description", default="")
    parser.add_argument("--out", default="")
    args = parser.parse_args(argv)
    path = generate_ics(args.summary, args.start, args.minutes, args.location, args.description, args.out)
    print(str(path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
