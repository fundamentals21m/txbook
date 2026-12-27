# Every Byte Tells a Story (`txbook`) — HTML web edition

Interactive HTML edition of **Bitcoin Transactions: Every Byte Tells a Story** (Imagined by Brian Hirschfield), live at `https://txbook.magicinternetmath.com`.

- Chapter 21 is `ch21.html` ("SHRINCS with secp256k1 and P-521", Part VII · Proposed Upgrades).
- **LaTeX source, PDF and scripts repository:** [`fundamentals21m/txbook-source`](https://github.com/fundamentals21m/txbook-source) (authoritative for LaTeX facts and size scripts).

## Improving Chapter 21

- **Development specification, real-specimen verifier and task board** live in `txbook-source`:
  - Spec: `docs/ch21-development.md` in `fundamentals21m/txbook-source`
  - Issues: GitHub Issues labelled `ch21` in `fundamentals21m/txbook-source` (each section issue names the exact edits for both `ch21.html` here and `bitcoin-transactions.tex` there, and one section must update both formats).
- **Do not edit `web/` in `txbook-source`:** that directory there is a stale pre-Chapter-21 HTML mirror. The live HTML source is root `ch*.html` in this repository.
- HTML changes that touch inline `<script>` blocks must pass `node --check` on the extracted script before a PR is opened.
