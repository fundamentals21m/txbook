# Every Byte Tells a Story (`txbook`) — HTML web edition

Interactive HTML edition of **Bitcoin Transactions: Every Byte Tells a Story** (Imagined by Brian Hirschfield), live at `https://txbook.magicinternetmath.com`.

- Chapter 21 is `ch21.html` ("SHRINCS with secp256k1 and P-521", Part VII · Proposed Upgrades).
- **LaTeX source, PDF and scripts repository:** [`fundamentals21m/txbook-source`](https://github.com/fundamentals21m/txbook-source) (authoritative for LaTeX facts and size scripts).

## Improving Chapter 21 (pull requests & agent swarms)

- **Single Start-Here task board and copy-paste swarm prompt:** https://github.com/fundamentals21m/txbook/issues/10
- **Agent rules file:** `AGENTS.md` in this repository root.
- **Contributor PRs edit root `ch21.html` in this repository only** (one issue = one task = one PR against `base: main`). LaTeX and PDF sync are done by the maintainer after HTML PRs merge.
- **Offline verifier included here:** run `python3 -B scripts/ch21/ch21_specimens.py` (Python 3.11+, standard library only, no node or network needed). HTML changes that touch inline `<script>` blocks must also pass `node --check` on the extracted script before a PR is opened (exact command in `AGENTS.md`).
- **Do not edit `web/` in `txbook-source`:** that directory there is a stale pre-Chapter-21 HTML mirror. The live HTML source is root `ch*.html` in this repository.
