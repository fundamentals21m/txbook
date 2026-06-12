# txbook Audit Report

Complete audit of *Bitcoin Transactions: Every Byte Tells a Story* across LaTeX source and HTML web version.

- Generated: 2026-04-17 (updated post-fix)
- Units audited: **25 / 25**
- Findings logged: **31**
- Fixed / resolved: **31**
- Open: **0**

## Fix-phase outcome

- **27 real findings fixed in source** (HTML in `/Users/brianhirschfield/Claude/txbook/`, LaTeX untouched in the end).
- **4 false positives** closed: `ch11-001`, `ch11-002`, `ch12-001` (root cause: initial Explore agent used `grep ^\chapter{` which misses the short-title form `\chapter[...]{...}`; LaTeX actually has Ch 11 at line 7089); and `infra-004` (tool file exists at `anyonecanpay-demo/index.html`, a directory at repo root rather than `tools/anyonecanpay-demo.html`).
- **1 marked wontfix / doc-only**: `infra-005` (20 of 21 tools have external CDN/API dependencies — inherent to the interactive tool design, not a code bug).

## Changes made to HTML (txbook/)

- `ch01.html` — added missing 32-char continuation to the first-ever txid (`ch01-001`)
- `ch07.html` — title updated: "Threshold" → "Protocol" to match LaTeX (title, og:title, twitter:title, h1) (`ch07-001`)
- `ch08.html` — broken KaTeX `\(14\)` → `\(\frac{1}{4}\)` in witness discount section (`ch08-001`); forward ref Ch 10 → Ch 11 (`ch08-002`)
- `ch09.html` — removed 3 redundant BIP 143 links in warning box (`ch09-001`)
- `ch14.html` — removed stray `sloppypar` token at end of intro paragraph (`ch14-001`)
- `ch15.html` — fixed `O( n)` → `O(\log n)` in two places (Merkle proof verification, `ch15-001`); expanded witness commitment explanation (`ch15-002`); reconciled 40-byte / 32-byte OpenTimestamps figure (`ch15-003`)
- `ch16.html` — added BIP 125 inherited-signaling note below the nSequence table (`ch16-001`)
- `ch17.html` — rephrased RBF threshold wording (`ch17-001`); clarified BIP 125 Rule 2 confirmed inputs are allowed (`ch17-002`); added bit-31 operational explanation (`ch17-003`); clarified policy vs consensus language on ancestor limits (`ch17-004`)
- `ch18.html` — expanded obscured-commitment rationale (`ch18-001`); added OP_IF branch-selection explanation (`ch18-002`); expanded penalty game-theory (`ch18-003`)
- `ch19.html` — extended envelope-tag bullet to include tag 9 and tag 11 delegate (`ch19-001`); added total-witness-payload line (`ch19-002`); pinned Ordinals BIP link from master to tag 0.24.0 (`ch19-003`)
- `ch20.html` — added TLV parity motivation to the odd/even tag rule (`ch20-001`)
- `appC.html` — added §C.6.1 Schnorr signature table (`appC-001`)
- `appD.html` — added FIPS 180-4 comment above SHA-256 K constants (`appD-001`)

## Changes made to infra

- `frontmatter.html` — added full OG + Twitter + canonical meta tags (`infra-001`)
- `vercel.json` — added Referrer-Policy, Permissions-Policy, HSTS headers. CSP intentionally not added (baseline CSP risks breaking inline KaTeX/iframes; leaving to user judgement) (`infra-002`)
- `style.css` — added `:focus-visible` outline styles and `prefers-reduced-motion` media query (`infra-003`)
- `issue_tracker/config.py` — moved `anyonecanpay-demo` out of `TOOLS` (which assumes `tools/*.html`) into a new `STANDALONE_TOOLS` dict pointing to the actual path (`infra-004`, false positive from audit)

## LaTeX source

**No changes.** The 9 `Chapter~11` ref edits I made during the mis-scoped fix attempt were all reverted before any new content was written. `grep -c 'Chapter~11'` returns 9 (unchanged). The file still has 20 `\chapter` entries + 4 appendices (use `grep -cE '^\\chapter(\[|\{)'` to count — the short-title form at line 7089 requires the expanded pattern).

## Known audit limitations (unchanged from original)

- Interactive tools were not executed; static audit only.
- Specimen hex was visually inspected, not consensus-validated.
- KaTeX vs pdflatex rendering drift may produce additional parity findings during a full side-by-side render.
- Chapter 2–7 and Appendix A were surveyed shallowly by Agent 1 — only the ch01 txid finding emerged. A deeper pass through those units would probably find more.

## Tracker

Open http://localhost:8766 to browse findings. Each has `fix`, `fix_files`, and `learning` populated for the items that were resolved.