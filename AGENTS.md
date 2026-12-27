# Agent instructions — `fundamentals21m/txbook`

Repository: HTML web edition of *Bitcoin Transactions: Every Byte Tells a Story*.
Live site: `https://txbook.magicinternetmath.com`. Do **not** deploy, run `vercel`, push directly to `main`, or merge pull requests yourself.

## Canonical task board

All pull-request work on Chapter 21 (**"SHRINCS with secp256k1 and P-521"**) is tracked in **one Start-Here issue**:

- **Start-Here task board:** https://github.com/fundamentals21m/txbook/issues/10

Read that issue first. Pick one open task issue linked from it whose dependencies are already merged and that has no open PR or unexpired claim comment (< 24 h old). Comment `Claiming (branch ch21/issue-<N>)` on that issue before editing.

## Scope for contributor PRs

- **Edit only root `ch21.html`** on branch `ch21/issue-<N>` from current `main`, and only the section spans named in your task issue.
- Open a pull request to `fundamentals21m/txbook` (`base: main`), or from your fork if you do not have push access. Reference `Part of #<N>` in the PR body and link the PR in a comment on issue #N.
- Do **not** edit Exercises or Solutions (`<h2 id="exercises">`, `<h2 id="solutions">`) in section PRs — put proposed new exercises and matching solutions in your PR body for the Exercises integration task.
- Do **not** edit `web/` in `txbook-source` (stale mirror, not deployed). Do not open LaTeX/PDF PRs on `txbook-source` for these tasks — the maintainer syncs LaTeX and rebuilds the PDF after HTML PRs merge.
- Do not commit `.DS_Store`, `__pycache__/`, or build artifacts. Stage explicit file paths only.

## Required checks before pushing (run from repo root)

Both must exit `0` (`python3` must be **3.11+**; verifier is offline stdlib-only, no node, no network, no packages):

```bash
python3 -B scripts/ch21/ch21_specimens.py
python3 -B -c "import re; h=open('ch21.html').read(); open('/tmp/ch21-inline-check.js','w').write('\n;\n'.join(m.group(1) for m in re.finditer(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', h, re.S)))" && node --check /tmp/ch21-inline-check.js
```

Expected verifier line: `ALL CHAPTER 21 SPECIMEN & MODEL CHECKS PASSED (6 real confirmed regtest spends, 19 negative tests).`

If you add numbers or table rows to Chapter 21, verify them from `scripts/ch21/ch21_sizes.py` or `python3 -B scripts/ch21/ch21_specimens.py --json` — never hand-type long hex strings. Size figures in `scripts/ch21/` are the Python reference model for this chapter.

## Content rules

- Keep every existing feature and heading `id` attribute (only change IDs if your task issue explicitly specifies a new `id` for a new section).
- Preserve heading format `<h2 id="..."><span style="color:var(--warm-gray,#807669);margin-right:0.4em">21.x</span>Title</h2>` (and `<h3>` for `21.x.y`).
- Use existing `style.css` box classes (`box insight`, `box warning`, `box history`, `box hexbox`, `box parsebox`) with truthful box titles (never "From the Codebase" for book-written scripts).
- Pin external GitHub links to full commit SHAs, never branch names. Escape `<` in HTML text (`&lt;`) and use `‹48 B›` style in Script Lab JS strings. Never mention or reintroduce the removed node Tripwire.
- Full verified numbers and content briefs are in each task issue body; deeper spec notes live at `https://github.com/fundamentals21m/txbook-source/blob/main/docs/ch21-development.md`.
