# txbook Audit Tracker

Issue tracker for the complete audit of "Bitcoin Transactions: Every Byte Tells a Story".

29 units: 21 chapters (`ch01`–`ch21`) + 7 appendices (`appA`–`appG`) + 1 `infra` unit for cross-cutting deployment / OG / tool-health findings.

## Run

```
cd /Users/brianhirschfield/Claude/txbook/issue_tracker
python3 server.py     # http://127.0.0.1:19246
```

Re-seed empty data files (idempotent):

```
python3 bootstrap.py
```

Progress snapshot:

```
python3 run_audit.py
```

## Audit dimensions

- **content** — math, protocol correctness, code, hex specimens
- **parity** — LaTeX↔HTML divergences (LaTeX authoritative for facts)
- **links-tools** — broken internal/external links, interactive tool health, cross-refs
- **ux-deploy** — accessibility, KaTeX, mobile, OG metadata, live-site health

## Issue schema

```json
{
  "id": "ch07-012",
  "location": "§7.3 / LaTeX L2341 / ch07.html#sighash",
  "category": "parity",
  "dimension": "parity",
  "severity": "high | med | low",
  "format": "html | latex | both",
  "status": "open | in_progress | fixed | verified",
  "description": "...",
  "evidence": "quoted text / hex / URL",
  "expected": "LaTeX-authoritative value (for parity)",
  "fix": null,
  "fix_files": [],
  "learning": null,
  "learning_promoted": false
}
```

Categories: `content-math`, `content-protocol`, `content-code`, `content-hex`, `parity`, `link-internal`, `link-external`, `tool`, `cross-ref`, `ux-a11y`, `ux-katex`, `ux-mobile`, `deploy`.

## Resume semantics

Each unit file has `audit_status`: `pending` → `in_progress` → `complete`. An agent must flip to `in_progress` (stamping `auditor_agent` and `audit_started`) before working, and to `complete` when done. Stale `in_progress` (>1h) may be taken over by a new agent.

Atomic writes: the server writes to `data/<unit>.tmp` then `os.rename()` to avoid corruption on SIGKILL.

## API

| Method | Path                                  | Purpose                       |
|--------|---------------------------------------|-------------------------------|
| GET    | /api/units                            | List all units + summaries    |
| GET    | /api/meta                             | Categories, dimensions, tools |
| GET    | /api/units/{id}                       | One unit with issues          |
| POST   | /api/units/{id}/issues                | Create issue                  |
| PATCH  | /api/units/{id}/status                | Update audit_status           |
| PUT    | /api/issues/{id}                      | Update issue fields           |
| DELETE | /api/issues/{id}                      | Remove issue                  |
| GET    | /api/summary                          | Roll-up across all units      |
| GET    | /api/tool-health                      | Tool audit coverage           |
| GET    | /api/learnings                        | Extracted learnings           |
| GET    | /api/duplicates                       | Near-duplicate findings       |

## Known audit finding (logged at bootstrap)

LaTeX has 19 main chapters + 4 appendices; HTML has 20 chapters + 4 appendices. HTML split out `ch11.html` (Wrapped SegWit) but the LaTeX source was not updated to match, so every `Chapter~N` reference for N ≥ 11 in LaTeX is off-by-one relative to HTML. Filed on `ch11` and cross-linked from LaTeX chapters that reference it.
