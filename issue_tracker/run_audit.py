"""
Supervisor: show audit progress across the 25 units.

Reads `audit_status`, `auditor_agent`, counts issues by status.
Prints a table. Does not dispatch agents — that's orchestrated by
the parent Claude session.
"""

import json
import sys
from pathlib import Path

TRACKER_DIR = Path(__file__).parent
sys.path.insert(0, str(TRACKER_DIR))

from config import UNITS

DATA_DIR = TRACKER_DIR / "data"


def main():
    rows = []
    totals = {"open": 0, "in_progress": 0, "fixed": 0, "verified": 0}
    progress = {"pending": 0, "in_progress": 0, "complete": 0}

    for uid in sorted(UNITS.keys(), key=lambda k: UNITS[k]["order"]):
        f = DATA_DIR / f"{uid}.json"
        if not f.exists():
            rows.append((uid, UNITS[uid]["title"][:40], "MISSING", "-", 0, 0, 0, 0))
            continue
        with open(f) as fh:
            data = json.load(fh)
        s = data.get("summary", {})
        status = data.get("audit_status", "pending")
        agent = data.get("auditor_agent", "") or "-"
        progress[status] = progress.get(status, 0) + 1
        for k in totals:
            totals[k] += s.get(k, 0)
        rows.append((
            uid, UNITS[uid]["title"][:40], status, agent,
            s.get("open", 0), s.get("in_progress", 0),
            s.get("fixed", 0), s.get("verified", 0),
        ))

    print(f"{'Unit':<8}{'Title':<42}{'Audit':<14}{'Agent':<18}{'O':>4}{'IP':>4}{'Fx':>4}{'Vf':>4}")
    print("-" * 98)
    for r in rows:
        print(f"{r[0]:<8}{r[1]:<42}{r[2]:<14}{r[3]:<18}{r[4]:>4}{r[5]:>4}{r[6]:>4}{r[7]:>4}")
    print("-" * 98)
    print(f"{'TOTAL':<64}{totals['open']:>4}{totals['in_progress']:>4}{totals['fixed']:>4}{totals['verified']:>4}")
    print()
    print(f"Audit coverage: {progress['complete']}/{len(UNITS)} complete · "
          f"{progress['in_progress']} in progress · {progress['pending']} pending")


if __name__ == "__main__":
    main()
