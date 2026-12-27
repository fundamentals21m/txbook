#!/usr/bin/env python3
"""
txbook Issue Tracker Server (port 8766).

Zero-dependency HTTP server (Python stdlib only).
Data stored as JSON files in data/.
One JSON per unit (25 total): 20 chapters + 4 appendices + infra.

Usage:
    python issue_tracker/server.py
    Open http://localhost:8766
"""

import json
import os
import sys
from datetime import datetime, timezone
from hashlib import sha256
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse

TRACKER_DIR = Path(__file__).parent
sys.path.insert(0, str(TRACKER_DIR))

from config import UNITS, CATEGORIES, DIMENSIONS, DIMENSION_COLORS, TOOLS, PORT

DATA_DIR = TRACKER_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)


# ---- Persistence ----

def unit_file(unit_id):
    return DATA_DIR / f"{unit_id}.json"


def load_unit(unit_id):
    f = unit_file(unit_id)
    if f.exists():
        with open(f) as fh:
            return json.load(fh)
    return None


def save_unit(unit_id, data):
    f = unit_file(unit_id)
    tmp = f.with_suffix(".tmp")
    data["summary"] = compute_summary(data.get("issues", []))
    with open(tmp, "w") as fh:
        json.dump(data, fh, indent=2)
    os.rename(tmp, f)


def compute_summary(issues):
    summary = {"open": 0, "in_progress": 0, "fixed": 0, "verified": 0}
    for issue in issues:
        s = issue.get("status", "open")
        if s in summary:
            summary[s] += 1
    return summary


def make_empty_unit(unit_id):
    meta = UNITS.get(unit_id, {})
    return {
        "unit": unit_id,
        "title": meta.get("title", unit_id),
        "kind": meta.get("kind", "chapter"),
        "html_file": meta.get("html_file"),
        "latex_chapter": meta.get("latex_chapter"),
        "latex_line_range": meta.get("latex_line_range"),
        "note": meta.get("note"),
        "audit_status": "pending",
        "audit_started": None,
        "audit_completed": None,
        "auditor_agent": None,
        "issues": [],
        "summary": {"open": 0, "in_progress": 0, "fixed": 0, "verified": 0},
    }


def next_issue_id(unit_id, issues):
    prefix = f"{unit_id}-"
    max_seq = 0
    for issue in issues:
        iid = issue.get("id", "")
        if iid.startswith(prefix):
            try:
                seq = int(iid[len(prefix):])
                max_seq = max(max_seq, seq)
            except ValueError:
                pass
    return f"{unit_id}-{max_seq + 1:03d}"


def find_issue(issue_id):
    """Return (unit_id, data, idx) or (None, None, None)."""
    # issue_id format: unitid-NNN (e.g. ch07-012, infra-003)
    last_dash = issue_id.rfind("-")
    if last_dash < 0:
        return None, None, None
    unit_id = issue_id[:last_dash]
    if unit_id not in UNITS:
        return None, None, None
    data = load_unit(unit_id)
    if not data:
        return unit_id, None, None
    for i, issue in enumerate(data.get("issues", [])):
        if issue.get("id") == issue_id:
            return unit_id, data, i
    return unit_id, data, None


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---- Aggregation ----

def build_unit_list():
    units = []
    for uid in sorted(UNITS.keys(), key=lambda k: UNITS[k]["order"]):
        meta = UNITS[uid]
        data = load_unit(uid)
        summary = data["summary"] if data else {"open": 0, "in_progress": 0, "fixed": 0, "verified": 0}
        units.append({
            "unit": uid,
            "title": meta["title"],
            "kind": meta["kind"],
            "html_file": meta.get("html_file"),
            "latex_chapter": meta.get("latex_chapter"),
            "latex_line_range": meta.get("latex_line_range"),
            "note": meta.get("note"),
            "audit_status": (data or {}).get("audit_status", "pending"),
            "summary": summary,
        })
    return units


def build_summary():
    by_dim = {d: {"high": 0, "med": 0, "low": 0, "total": 0} for d in DIMENSIONS}
    by_category = {}
    by_format = {"html": 0, "latex": 0, "both": 0}
    by_status = {"open": 0, "in_progress": 0, "fixed": 0, "verified": 0}
    top_high = []
    parity_count = 0
    dead_links = []
    audit_progress = {"pending": 0, "in_progress": 0, "complete": 0, "total": 0}

    for uid in UNITS:
        data = load_unit(uid)
        audit_progress["total"] += 1
        audit_progress[(data or {}).get("audit_status", "pending")] = \
            audit_progress.get((data or {}).get("audit_status", "pending"), 0) + 1
        if not data:
            continue
        for issue in data.get("issues", []):
            dim = issue.get("dimension", "content")
            sev = issue.get("severity", "med")
            cat = issue.get("category", "")
            fmt = issue.get("format", "html")
            status = issue.get("status", "open")

            if dim in by_dim:
                by_dim[dim]["total"] += 1
                if sev in by_dim[dim]:
                    by_dim[dim][sev] += 1
            by_category[cat] = by_category.get(cat, 0) + 1
            if fmt in by_format:
                by_format[fmt] += 1
            if status in by_status:
                by_status[status] += 1

            if cat == "parity":
                parity_count += 1
            if cat == "link-external" and status == "open":
                dead_links.append({
                    "id": issue["id"],
                    "unit": uid,
                    "description": issue.get("description", ""),
                    "evidence": issue.get("evidence", ""),
                })
            if sev == "high" and status == "open":
                top_high.append({
                    "id": issue["id"],
                    "unit": uid,
                    "category": cat,
                    "dimension": dim,
                    "description": issue.get("description", ""),
                })

    top_high.sort(key=lambda x: x["unit"])
    return {
        "audit_progress": audit_progress,
        "by_dimension": by_dim,
        "by_category": by_category,
        "by_format": by_format,
        "by_status": by_status,
        "parity_count": parity_count,
        "dead_links": dead_links,
        "top_high": top_high[:20],
    }


def build_learnings():
    items = []
    for uid in sorted(UNITS.keys(), key=lambda k: UNITS[k]["order"]):
        data = load_unit(uid)
        if not data:
            continue
        for issue in data.get("issues", []):
            if issue.get("learning"):
                items.append({
                    "id": issue["id"],
                    "unit": uid,
                    "unit_title": UNITS[uid]["title"],
                    "category": issue.get("category", ""),
                    "dimension": issue.get("dimension", ""),
                    "description": issue.get("description", ""),
                    "learning": issue["learning"],
                    "learning_promoted": issue.get("learning_promoted", False),
                })
    return items


def build_tool_health():
    # Read infra.json; return any issues tagged category=tool plus coverage
    data = load_unit("infra") or make_empty_unit("infra")
    checked = {}
    for issue in data.get("issues", []):
        if issue.get("category") != "tool":
            continue
        # evidence is expected to contain tool name or URL
        ev = issue.get("evidence", "") or issue.get("description", "")
        for t in TOOLS:
            if t in ev:
                checked.setdefault(t, []).append({
                    "id": issue["id"],
                    "severity": issue.get("severity"),
                    "status": issue.get("status"),
                    "description": issue.get("description"),
                })
    return {
        "tools": [{"name": t, "issues": checked.get(t, [])} for t in TOOLS],
        "unchecked_count": sum(1 for t in TOOLS if t not in checked),
    }


def find_duplicates():
    """Group issues by description-hash across all units."""
    seen = {}
    for uid in UNITS:
        data = load_unit(uid)
        if not data:
            continue
        for issue in data.get("issues", []):
            desc = (issue.get("description", "") or "").strip().lower()
            if not desc:
                continue
            h = sha256(desc.encode()).hexdigest()[:12]
            seen.setdefault(h, []).append({
                "id": issue["id"],
                "unit": uid,
                "description": issue.get("description", ""),
            })
    return {h: items for h, items in seen.items() if len(items) > 1}


# ---- HTTP handler ----

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def send_json(self, data, status=200):
        body = json.dumps(data, indent=2).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", len(body))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def send_error_json(self, status, message):
        self.send_json({"error": message}, status)

    def read_body(self):
        length = int(self.headers.get("Content-Length", 0))
        if length == 0:
            return {}
        return json.loads(self.rfile.read(length))

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, PATCH, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        path = urlparse(self.path).path

        if path in ("/", "/index.html"):
            html = TRACKER_DIR / "index.html"
            if html.exists():
                body = html.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", len(body))
                self.end_headers()
                self.wfile.write(body)
            else:
                self.send_error_json(404, "index.html not found")
            return

        if path == "/api/units":
            self.send_json(build_unit_list())
            return

        if path == "/api/meta":
            self.send_json({
                "categories": CATEGORIES,
                "dimensions": DIMENSIONS,
                "dimension_colors": DIMENSION_COLORS,
                "tools": TOOLS,
            })
            return

        if path.startswith("/api/units/"):
            unit_id = path.split("/")[3]
            if unit_id not in UNITS:
                self.send_error_json(404, f"Unknown unit: {unit_id}")
                return
            data = load_unit(unit_id) or make_empty_unit(unit_id)
            self.send_json(data)
            return

        if path == "/api/summary":
            self.send_json(build_summary())
            return

        if path == "/api/learnings":
            self.send_json(build_learnings())
            return

        if path == "/api/tool-health":
            self.send_json(build_tool_health())
            return

        if path == "/api/duplicates":
            self.send_json(find_duplicates())
            return

        self.send_error_json(404, "Not found")

    def do_POST(self):
        path = urlparse(self.path).path

        # POST /api/units/<id>/issues — create issue
        if path.startswith("/api/units/") and path.endswith("/issues"):
            unit_id = path.split("/")[3]
            if unit_id not in UNITS:
                self.send_error_json(404, f"Unknown unit: {unit_id}")
                return

            body = self.read_body()
            if not body.get("description"):
                self.send_error_json(400, "description is required")
                return

            data = load_unit(unit_id) or make_empty_unit(unit_id)
            now = now_iso()

            cat = body.get("category", "content-protocol")
            dim = CATEGORIES.get(cat, {}).get("dimension", "content")

            issue = {
                "id": next_issue_id(unit_id, data["issues"]),
                "location": body.get("location", ""),
                "category": cat,
                "dimension": dim,
                "severity": body.get("severity", "med"),
                "format": body.get("format", "html"),
                "status": "open",
                "description": body["description"],
                "evidence": body.get("evidence", ""),
                "expected": body.get("expected", ""),
                "created": now,
                "updated": now,
                "fix": None,
                "fix_files": [],
                "verified": False,
                "verified_at": None,
                "learning": None,
                "learning_promoted": False,
            }
            data["issues"].append(issue)
            save_unit(unit_id, data)
            self.send_json(issue, 201)
            return

        self.send_error_json(404, "Not found")

    def do_PUT(self):
        path = urlparse(self.path).path

        # PUT /api/issues/<id>
        if path.startswith("/api/issues/"):
            issue_id = path.split("/")[3]
            unit_id, data, idx = find_issue(issue_id)
            if data is None or idx is None:
                self.send_error_json(404, f"Issue {issue_id} not found")
                return

            body = self.read_body()
            issue = data["issues"][idx]
            now = now_iso()

            updatable = [
                "location", "category", "severity", "format", "status",
                "description", "evidence", "expected", "fix", "fix_files",
                "verified", "verified_at", "learning", "learning_promoted",
            ]
            for field in updatable:
                if field in body:
                    issue[field] = body[field]
            # Re-derive dimension if category changes
            if "category" in body:
                issue["dimension"] = CATEGORIES.get(body["category"], {}).get("dimension", issue.get("dimension", "content"))
            issue["updated"] = now
            if body.get("verified") and not issue.get("verified_at"):
                issue["verified_at"] = now

            data["issues"][idx] = issue
            save_unit(unit_id, data)
            self.send_json(issue)
            return

        self.send_error_json(404, "Not found")

    def do_PATCH(self):
        path = urlparse(self.path).path

        # PATCH /api/units/<id>/status — update audit_status
        if path.startswith("/api/units/") and path.endswith("/status"):
            unit_id = path.split("/")[3]
            if unit_id not in UNITS:
                self.send_error_json(404, f"Unknown unit: {unit_id}")
                return
            body = self.read_body()
            new_status = body.get("audit_status")
            if new_status not in ("pending", "in_progress", "complete"):
                self.send_error_json(400, "audit_status must be pending|in_progress|complete")
                return

            data = load_unit(unit_id) or make_empty_unit(unit_id)
            data["audit_status"] = new_status
            if "auditor_agent" in body:
                data["auditor_agent"] = body["auditor_agent"]
            now = now_iso()
            if new_status == "in_progress" and not data.get("audit_started"):
                data["audit_started"] = now
            if new_status == "complete":
                data["audit_completed"] = now
            save_unit(unit_id, data)
            self.send_json(data)
            return

        self.send_error_json(404, "Not found")

    def do_DELETE(self):
        path = urlparse(self.path).path

        if path.startswith("/api/issues/"):
            issue_id = path.split("/")[3]
            unit_id, data, idx = find_issue(issue_id)
            if data is None or idx is None:
                self.send_error_json(404, f"Issue {issue_id} not found")
                return
            deleted = data["issues"].pop(idx)
            save_unit(unit_id, data)
            self.send_json({"deleted": deleted["id"]})
            return

        self.send_error_json(404, "Not found")


def main():
    server = HTTPServer(("127.0.0.1", PORT), Handler)
    print("txbook Issue Tracker running at http://127.0.0.1:19246")
    print(f"Data directory: {DATA_DIR}")
    print("Press Ctrl+C to stop")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        server.server_close()


if __name__ == "__main__":
    main()
