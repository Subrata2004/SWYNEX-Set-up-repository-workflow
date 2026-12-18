import csv
import sys
from pathlib import Path

REQUIRED_FIELDS = ["run_id", "stage", "status", "duration_seconds", "version"]
VALID_STAGES = {"received", "processing", "shipped", "complete"}
VALID_STATUSES = {"open", "pending", "closed"}


def validate_csv(file_path: str) -> int:
    path = Path(file_path)
    if not path.exists():
        print(f"ERROR: File not found: {file_path}")
        return 1

    with path.open(mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            print("ERROR: CSV file is empty or missing headers.")
            return 1

        missing_cols = [col for col in REQUIRED_FIELDS if col not in reader.fieldnames]
        if missing_cols:
            print(f"ERROR: Missing required columns: {missing_cols}")
            return 1

        rows = list(reader)
        if not rows:
            print("ERROR: CSV contains headers but zero data records.")
            return 1

        errors = []
        for idx, row in enumerate(rows, start=2):  # line 2 = first data row
            # Rule 1: Do not silently replace missing values
            for field in REQUIRED_FIELDS:
                val = (row.get(field) or "").strip()
                if not val:
                    errors.append(f"Row {idx}: Missing value in '{field}'")

            # Rule 2: Stage constraint
            stage = (row.get("stage") or "").strip().lower()
            if stage and stage not in VALID_STAGES:
                errors.append(f"Row {idx}: Invalid stage '{stage}' (allowed: {sorted(VALID_STAGES)})")

            # Rule 3: Status constraint
            status = (row.get("status") or "").strip().lower()
            if status and status not in VALID_STATUSES:
                errors.append(f"Row {idx}: Invalid status '{status}' (allowed: {sorted(VALID_STATUSES)})")

            # Rule 4: Duration must be a non-negative integer (seconds)
            dur_raw = (row.get("duration_seconds") or "").strip()
            if dur_raw:
                try:
                    dur = int(dur_raw)
                    if dur < 0:
                        errors.append(f"Row {idx}: duration_seconds cannot be negative ({dur})")
                except ValueError:
                    errors.append(f"Row {idx}: duration_seconds must be an integer, got '{dur_raw}'")

        if errors:
            print(f"VALIDATION FAILED for {file_path} ({len(errors)} error(s)):")
            for err in errors:
                print(f"  - {err}")
            return 1

    print(f"VALIDATION PASSED: {file_path} ({len(rows)} valid records)")
    return 0


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "data/working/practice-data-working.csv"
    sys.exit(validate_csv(target))