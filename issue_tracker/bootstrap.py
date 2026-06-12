"""
Create empty data/<unit>.json files for all 25 units, one-shot.
Idempotent: skips files that already exist. Run from issue_tracker/.
"""

import json
import sys
from pathlib import Path

TRACKER_DIR = Path(__file__).parent
sys.path.insert(0, str(TRACKER_DIR))

from config import UNITS
from server import make_empty_unit, DATA_DIR

DATA_DIR.mkdir(exist_ok=True)

created = 0
skipped = 0
for unit_id in sorted(UNITS.keys(), key=lambda k: UNITS[k]["order"]):
    f = DATA_DIR / f"{unit_id}.json"
    if f.exists():
        skipped += 1
        continue
    data = make_empty_unit(unit_id)
    with open(f, "w") as fh:
        json.dump(data, fh, indent=2)
    created += 1

print(f"Created {created} unit files, skipped {skipped} existing.")
print(f"Total units: {len(UNITS)}")
