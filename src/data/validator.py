import logging
import requests
from typing import List, Dict, Any
from src.data.storage import DatabaseManager

logger = logging.getLogger("DataValidator")


class DataValidator:
    """
    Validates data quality for manuscripts and folios in the database.
    Returns structured quality reports.
    """

    def __init__(self, db: DatabaseManager = None):
        self.db = db

    def validate_all(self, db: DatabaseManager = None) -> Dict[str, Any]:
        """
        Run all validation checks against the database.
        Returns a quality report.
        """
        target_db = db or self.db
        if not target_db:
            raise ValueError("No database provided")

        manuscripts = target_db.get_all_manuscripts()

        report = {
            "total_manuscripts": len(manuscripts),
            "checks": {},
            "pass_rate": 0.0,
        }

        checks_passed = 0
        checks_total = 0

        # Check 1: Required fields
        missing_fields = []
        for ms in manuscripts:
            if not ms.get("shelfmark") or not ms.get("title"):
                missing_fields.append(ms.get("ark_id", "unknown"))
        report["checks"]["required_fields"] = {
            "passed": len(missing_fields) == 0,
            "failures": missing_fields,
            "detail": f"{len(manuscripts) - len(missing_fields)}/{len(manuscripts)} have required fields"
        }
        checks_total += 1
        if len(missing_fields) == 0:
            checks_passed += 1

        # Check 2: Date range validity
        bad_dates = []
        for ms in manuscripts:
            d_min = ms.get("date_min")
            d_max = ms.get("date_max")
            if d_min is not None and d_max is not None:
                if d_min > d_max or d_min < 500 or d_max > 2100:
                    bad_dates.append(ms.get("ark_id", "unknown"))
        report["checks"]["date_ranges"] = {
            "passed": len(bad_dates) == 0,
            "failures": bad_dates,
            "detail": f"{len(manuscripts) - len(bad_dates)}/{len(manuscripts)} have valid dates"
        }
        checks_total += 1
        if len(bad_dates) == 0:
            checks_passed += 1

        # Check 3: Geocoding coverage
        geocoded = [ms for ms in manuscripts if ms.get("lat") is not None]
        geo_rate = len(geocoded) / max(len(manuscripts), 1)
        report["checks"]["geocoding"] = {
            "passed": geo_rate > 0.0,  # At least some geocoded
            "coverage": f"{len(geocoded)}/{len(manuscripts)} ({geo_rate:.0%})",
            "detail": f"Geocoding coverage: {geo_rate:.0%}"
        }
        checks_total += 1
        if geo_rate > 0.0:
            checks_passed += 1

        # Check 4: Folio count
        total_folios = target_db.count_folios()
        report["checks"]["folios"] = {
            "passed": True,  # Informational
            "count": total_folios,
            "detail": f"{total_folios} folios in database"
        }
        checks_total += 1
        checks_passed += 1  # Informational, always passes

        report["pass_rate"] = checks_passed / max(checks_total, 1)
        report["checks_passed"] = checks_passed
        report["checks_total"] = checks_total

        return report

    def print_report(self, report: Dict[str, Any]):
        """Pretty-print the validation report."""
        print("\n" + "=" * 50)
        print("  DATA QUALITY REPORT")
        print("=" * 50)
        print(f"  Manuscripts:  {report['total_manuscripts']}")
        print(f"  Pass Rate:    {report['pass_rate']:.0%} ({report['checks_passed']}/{report['checks_total']})")
        print("-" * 50)

        for name, check in report["checks"].items():
            status = "✅" if check.get("passed") else "❌"
            print(f"  {status} {name}: {check.get('detail', '')}")
            if check.get("failures"):
                for f in check["failures"][:3]:
                    print(f"     ↳ {f}")

        print("=" * 50)
