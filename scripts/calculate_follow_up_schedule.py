#!/usr/bin/env python3
"""Calcule les deux relances en conservant l'heure et en sautant le week-end."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timedelta


def add_weekdays(value: datetime, days: int = 2) -> datetime:
    """Ajoute deux jours de semaine, soit la règle de 48 h de la campagne."""
    result = value
    remaining = days
    while remaining:
        result += timedelta(days=1)
        if result.weekday() < 5:
            remaining -= 1
    return result


def schedule(sent_at: datetime) -> dict[str, str]:
    follow_up_1 = add_weekdays(sent_at)
    follow_up_2 = add_weekdays(follow_up_1)
    return {
        "initial_email": sent_at.isoformat(),
        "follow_up_1": follow_up_1.isoformat(),
        "follow_up_2": follow_up_2.isoformat(),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--sent-at",
        required=True,
        help="Date ISO 8601 avec fuseau, par exemple 2026-09-14T09:00:00+02:00",
    )
    args = parser.parse_args()
    sent_at = datetime.fromisoformat(args.sent_at)
    if sent_at.tzinfo is None:
        raise SystemExit("--sent-at doit inclure un fuseau horaire")
    print(json.dumps(schedule(sent_at), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
