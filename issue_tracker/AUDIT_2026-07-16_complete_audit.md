# Complete Audit — txbook.magicinternetmath.com (2026-07-16 → 2026-07-18)

Full-site audit of *Every Byte Tells a Story — A Complete Guide to Bitcoin Transaction Anatomy*, plus both remediation passes. Companion to `AUDIT_2026-07-03_full_book.md` (the earlier full-book audit) and `AUDIT_REPORT.md` (April).

**Scope:** 30 book pages (index, frontmatter, ch01–ch20, appA–appG), 24 interactive tools (23 in `tools/` + anyonecanpay-demo), shared assets, Vercel deploy config, GitHub repo, and the issue tracker itself.

---

## 1. Audit methodology (2026-07-16, session ses_0922)

Four parallel audit lenses, all read-only, every finding evidenced with `file:line`:

1. **Structure & navigation** — TOC extraction, prev/next chain across all 28 pages, ~275 chapter cross-references and ~45 section references each read with context, tool linkage, specimen-count verification.
2. **Technical HTML/assets** — analytics-tag coverage, local asset resolution, KaTeX config, HTML structural sanity (54 files), external-link inventory (602 refs, 34 domains), vercel.json vs live headers.
3. **Issue tracker state** — all 300 issues loaded, schema/drift analysis, 12 sampled "fixed" issues re-verified against current HTML, the "202 issues fixed" headline reconciled against git history.
4. **Content quality** — all 13 specimens re-hashed (SHA-256d) and checked against ~35 live mempool.space API queries, all appD Rust listings compiled with `rustc`, cross-chapter numeric consistency recomputed, labels-as-claims lens, rendering artifacts, exercises/solutions counts.

Plus a live availability sweep: **all 58 site URLs returned 200**.

## 2. Findings

### Structure & navigation
- **D1** — `tools/pruning-explained.html` back-link pointed to ch18 (zero pruning content); topic lives in ch19 §19.6 / Appendix G.
- **D2** — `twitter-thread-pruning.html` deployed but orphaned (zero inbound links from 52 pages).
- **C1–C6** — "23 tools" stat strip vs "Twenty-four" grid on the same page; appG loop-back with no end-cap; TOC/title/H1 wording variants (ch07/17/18/20, appE); Preface absent from the index TOC; three appendix nav-label conventions; header nav covering only chapters 1–20.
- Verified clean: 28-page prev/next chain otherwise complete and bidirectional; **zero dangling cross-references**; "13 real specimens" claim exact; no 404s.

### Technical layer
- **D1** — anyonecanpay-demo was the only one of 54 pages missing the Vercel analytics tag.
- **D2** — the analytics commit (`155076d`) was pushed but **not deployed**; production served the Jul 4 build. (Root cause found later — see §4.)
- **D3** — duplicate IDs `s4`/`s5` in `tools/malleability.html` (latent, invalid HTML).
- Verified clean: zero broken local references; KaTeX 0.16.9 consistent on all 28 math pages; zero malformed external links; no mixed content; 5/5 security headers live.

### Issue tracker
- 300 issues (280 fixed, 18 verified, 2 open decision items: appB-002, ch03-004).
- **12/12 sampled fixes held** — no regressions.
- "202 issues fixed" reconciled exactly: 205 filed (185 + 20), infra-015 closed hours after the commit.
- Defects: README stale (25 units/4 appendices vs actual 28/7); 96 issues `medium` vs canonical `med` (silently excluded from dashboard rollups); 6 off-schema categories; 2 off-schema formats; 3 resolved issues with empty `fix_files`; **71 unpromoted learnings** (7 had been promoted to the study-guide-dual-format SKILL.md).

### Content
- **10 defects**, all fixed (see §3): wrong Block 728 date on index, wrong byte count in first-p2pkh tool, 2 stripped-size exercise mislabels (ch09/ch10), the false "520-byte individual witness item" warning box (ch10), appD's "every listing includes main()" overclaim (rustc-verified), frontmatter's false universal specimen claim, raw/broken TeX in two `title=` tooltips, frontmatter missing its H1.
- **All 13 specimens verified**: embedded hex recomputes to the linked txids; byte counts, weights, vsizes match both book and chain.
- appD Rust listings D.5–D.8 compile and run; outputs match the book's claims exactly.
- ch13 Taproot math independently recomputed (TapLeaf/TapBranch/TapTweak all match).

## 3. Remediation pass 1 (2026-07-17) — 15 fixes, all verified live

| Issue | Fix |
|---|---|
| infra-018 | index: Block 728 "August 19 2009" → **January 16, 2009** |
| ch05-008 | first-p2pkh tool: 258 → **274 bytes** (recomputed from embedded hex) |
| ch09-009 | exercise tuple → **(113, 561, 141)** (222 was total, not stripped) |
| ch10-008 | exercise tuple → **(126, 758, 190)** |
| ch10-009 | **false "520-byte witness item" box replaced** — verified against live Core master `policy.h` first |
| appD-009 | lede scoped to "Sections D.5 through D.8" (rustc-verified) |
| infra-019 | frontmatter specimen claim made truthful (constructed examples labeled synthetic) |
| ch01-013 / ch02-016 | raw/broken TeX removed from `title=` tooltips |
| infra-020 | frontmatter H1 added |
| infra-021 | pruning back-link → `ch19.html#the-storage-debate` |
| infra-022 | "23 tools" → **24** in all 5 spots (3 extra meta-tag instances found beyond the audit's two) |
| ch03-017 | malleability duplicated scenes renumbered **6/7** (distinct content preserved) |
| infra-023 | analytics tag added to anyonecanpay-demo |
| infra-024 | twitter-thread-pruning page deleted (Brian's call; zero inbound refs re-verified first) |

Commits `78bf907`, `0fafcde`, `6c99f18`. All 15 issues logged before editing, updated to `fixed` same-turn, then `verified` after live curl checks (18/18 passed).

## 4. The deploy block (root-caused 2026-07-17)

Production had served the Jul 4 build for 12 days despite pushes. Diagnosis via the Vercel REST API:

- Every deployment since Jul 16 was created then instantly **`BLOCKED`** — `readyStateReason: "Git author bhir@yahoo.com must have access to the team fundamentals21m's projects on Vercel to create deployments."` (`TEAM_ACCESS_REQUIRED`).
- The team (Pro, billing active) had begun enforcing its git-author rule after Jul 4; **all** repo commits — including previously deployable ones — were authored by `bhir@yahoo.com`.
- **Resolution (Brian's decisions):** `bhir@yahoo.com` retired permanently; global git email set to **bphirschfield@gmail.com** (the Vercel owner identity); one empty commit with the correct author made HEAD deployable. Deployment `txbook-f8k2biq50` built in 7s and aliased.
- Residual: the GitHub→Vercel integration still does not fire on pushes; deploys are CLI-only (`vercel deploy --prod` — note the CLI hangs unless stdin is closed: `< /dev/null`).

## 5. New finding during remediation → remediation pass 2 (2026-07-18)

While verifying the ch10 box against **live Bitcoin Core master** (`src/policy/policy.h`), discovered `MAX_STANDARD_P2WSH_SCRIPT_SIZE` is now **3,600 bytes** (was 10,000; lowered circa Core 26). The book taught 10,000 as a *consensus* limit in several places — false on both counts (policy, and stale value). Ten items executed:

| # | Item | Result |
|---|---|---|
| 1 | **ch10/ch07 "10,000" cluster** | Corrected to 3,600-byte Core relay policy across 12 sites (meta ×3, table, §10.7 retitle, What We Learned, L5 Q+A, P3; ch07 text + B1 question/answer recomputed 294→**105**, conclusion n=20 unchanged) |
| 2 | **appB-002** (open 14 days) | **Built the interactive Transaction Size Calculator** (Brian's call) — 6 types, live stripped/total/weight/vsize/fee + formula trace; math verified against the appendix's own tables in node |
| 3 | **ch03-004** (open 14 days) | **Part II divider ported from the PDF** to `part2.html` (timeline figure, epigraph, intro; ch03 → part2 → ch04 chain + TOC link). Note: the PDF has dividers for **all six parts** — the other five remain PDF-only (follow-up offered) |
| 4 | **Nav C2–C6** | appG "Home →" end-cap; uniform "Appendix X" labels; TOC titles match H1s; Preface added to TOC; header nav now covers Appendices A–G with active states on all 28 pages |
| 5 | **appC** | `0x81` row corrected to `ALL|ANYONECANPAY` |
| 6 | **appA** | Missing 0xff `OP_INVALIDOPCODE` row added — table now covers all 256 values |
| 7 | **Superlatives** | Unverifiable firsts softened ("one of the earliest"/"Early…"): SIGHASH_NONE/SINGLE, 0x81 ×3 (ch03, index, widget), Taproot/Tapscript widget titles. **USDT "genesis" and "first Rare Pepe" VERIFIED against the Omni and Counterparty registries** (creation txid/block match the book exactly) and kept — tooltips now cite the registries as authority |
| 8 | **Tracker hygiene** | README → 28 units/7 appendices; 96 `medium`→`med`; 6 off-schema categories + 2 formats remapped; 3 `fix_files` backfilled. Post-scan: zero violations |
| 9 | **71 unpromoted learnings** | Synthesized into `skills/study-guide-dual-format/SKILL.md` (6 pattern sections, every pattern ID-cited). 0 unpromoted remain. (Edit uncommitted in `math_academy_dev`, which has a pre-existing dirty state) |
| 10 | **Polish** | Full og/twitter meta on 22 pages; KaTeX SRI (sha384, computed from the live pinned files) on all 29 math pages; **CSP header live**, scoped to exactly what the site uses |

Commits `b53ff1c` (83 files, +1757/−966), `1450e67` (tracker verify). Deploy `txbook-lhwb5plwt`. **17/17 live curl checks passed**; rendered-page checks confirmed ch10 KaTeX, the appB calculator, and script-vm all work under the CSP.

## 6. Final state

- **Tracker: 328 issues — 0 open, 280 fixed, 48 verified** (30 verified across the two passes; 18 pre-existing).
- Production serves the current tree, including the previously-stuck analytics commit.
- Two ordering deviations acknowledged in their tracker entries: infra-026 and infra-027 were logged immediately after their edits rather than before (recorded in the same pass).

## 7. Open follow-ups (awaiting Brian)

1. **Port the other five part dividers** from the PDF (Foundations, SegWit, Taproot, Special, Protocol Layer) — same defect class as ch03-004, beyond the approved scope.
2. **Vercel GitHub integration** — not firing on pushes; check project settings if push-to-deploy is wanted.
3. **Pending `bhir@yahoo.com` team membership** — decline it in Vercel team → collaboration settings if present.
4. **Commit the SKILL.md learnings edit** in `math_academy_dev` (left uncommitted per that repo's workflow rules).

---

*Audit session: ses_0922 (2026-07-16). Remediation: 2026-07-17 and 2026-07-18. All findings evidenced with file:line in session records; all fixes verified live via curl and rendered-page inspection.*
