"""Run a reviewed CDPQ attempt under an already-recorded session authorization.

Each run requires its preceding safe failure/reconciliation and a new report.
This does not authorize final submission or an automatic repeat after failure.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from scripts.phase5_workday_cdpq_controlled_fill import run_gate


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous-report", required=True)
    parser.add_argument("--reconciliation-report", required=True)
    parser.add_argument("--report", required=True)
    parser.add_argument("--authorized-reviewed-fill", action="store_true")
    args = parser.parse_args()
    if not args.authorized_reviewed_fill:
        print("No browser action: an authorized reviewed fill must be explicitly selected.")
        return 2
    print("Reprise CDPQ autorisée : saisie vérifiée, un Continue intermédiaire, aucune soumission finale.")
    try:
        report = run_gate(
            Path(__file__).resolve().parents[1], advance_one_stage=True,
            reviewed_resume=(args.previous_report, args.reconciliation_report, args.report),
        )
    except Exception as exc:
        print(f"Arrêt : {type(exc).__name__}. Voir le rapport sûr ; aucune reprise automatique.")
        return 1
    print(f"Résultat : {report['status']} ; étape : {report['workflow_stage']} ; champs vérifiés : {report['fields_verified']}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
