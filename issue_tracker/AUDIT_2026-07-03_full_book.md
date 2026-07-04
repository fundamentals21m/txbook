# txbook Full-Book Quality & Laziness Audit — 2026-07-03

**Scope:** all 20 HTML chapters, 7 appendices, frontmatter/home/index, LaTeX build health, PDF↔HTML structural parity.
**Method:** mechanical checks run directly (parity_scan.py, per-chapter word-count deltas, link/anchor checker, inline-JS syntax check via `node -c`, build-log inspection); content review by 11 parallel read-only agents (one per 2–3 chapters); every reported finding re-verified against the raw file by printing the cited line before inclusion. Findings marked **[R]** had their arithmetic/facts independently recomputed by me; unmarked findings have the verbatim quote verified in-file with the semantic claim resting on the reviewing agent's recomputation (agents verified specimens against mempool.space and recomputed all hashes in Python).

**Known gaps (disclosed):**
- **ch19–ch20 received NO semantic line-by-line review** — that agent died on a session rate limit ("resets 6:40pm"). They were covered only by the sitewide defect-class scans (which found the broken Exercises/Solutions headings there and nothing else). The ch19 +231 word delta vs PDF is uninvestigated.
- `tools/*.html` (23 tools) were not deep-reviewed; only wiring reachable from chapters was checked.
- Figure-by-figure TikZ↔SVG parity was not systematically compared (only flagged where an agent noticed).
- On-chain specimen verification was performed by agents (mempool.space + Python recompute), not re-fetched by the orchestrator.

**Clean bill (verified):** chapter/appendix structure matches LaTeX exactly (27 = 20+7 both sides); parity_scan's single flag (ch07 heading title drift) is a false positive with identical content; LaTeX build log has 0 errors (only cosmetic font-shape warnings); PDF is current vs .tex; ALL inline JS parses; all internal links/anchors resolve except home.html's root-escaping demo link; no TODO/FIXME/placeholder stubs anywhere.

---

## A. CRITICAL — corrupt specimens, wrong constants, broken demos

A book whose promise is byte-level verifiability has several byte-level artifacts that do not decode:

1. **ch03.html:471 — secp256k1 curve order printed with 65 hex digits.** `n = FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF EBAAEDCE6AF48A03BBFD25E8CD0364141` — an extra F; the real order is `…FFFFFFFE BAAEDCE6…` (64 digits). The book's most fundamental cryptographic constant is wrong. **[R]** (digit count)
2. **ch03.html:369–371 — the 0x81 specimen hex is corrupt.** Odd hex-digit count; the compressed pubkey group `364537a` is 7 chars where the format uses 8. The specimen cannot decode as the transaction the prose describes. **[R]** (7-char group verified)
3. **ch15.html:227–233 — Counterparty specimen corrupt AND mislabeled.** The hexbox strips to 167 hex chars (odd — not decodable as bytes), and the payload after `6a 4c 4f` (~80–80.5 bytes) contradicts the stated `OP_PUSHDATA1, push 79 bytes` (repeated twice in prose). **[R]** (char count)
4. **ch02.html:196 — block height 500,000 encoded wrong twice.** Printed as `0x000750a0` (that's 479,392) stored as `a0 07 20 00`; correct is 0x07A120, minimal push `20 a1 07`. Violates the minimal-encoding rule stated in the same sentence. **[R]**
5. **ch10.html:58 — specimen viewer shows the wrong transaction.** `data-specimen="p2wsh_multisig"` resolves in tools/specimen-hex.js to the Block 941,495 tx (1-in/4-out, 478 B) while the chapter parses the Block 700,000 380-byte specimen — every byte in the viewer contradicts the chapter's tables.
6. **ch10.html:95,111 — P2WSH hash-check widget can never succeed.** Its default WitnessScript is actually ch06's P2SH redeemScript; its SHA-256 (`4e36be5a…`) never equals the hardcoded expected `701a8d40…`, so the green "matches" state is unreachable with shipped input.
7. **appE.html:191 — header timestamp annotation wrong.** `6626a1f3` = **Apr 22, 2024 17:44:19 UTC**, not the stated "Apr 23, 2024 14:19:31 UTC". **[R]** Also appE:172 calls the header "real" while prev_block/merkle_root are synthetic patterns, with an LE label contradicting the byte layout.
8. **appC.html:122 — coinbase null prevout given as `ffffffff…` (32 bytes).** It is 32 bytes of **zeros**; only the 4-byte vout is 0xFFFFFFFF.
9. **appC.html:120 — `fffffffe` labeled "RBF signal."** 0xfffffffe is precisely the RBF opt-OUT value (BIP 125 requires < 0xfffffffe).
10. **ch01.html:467 — H3 solution's s-value is 63 hex chars (31.5 bytes)** — a dropped digit in the second half.

## B. HIGH — wrong protocol claims / self-contradictions (most exist in BOTH formats)

Chapter-order list; each quote verified in-file:

- **ch01:263** — curve equation renders as `y^2 = x^3 + 7 p` (the `mod p` was flattened; as printed the math is wrong).
- **ch01:505** — solution B1 teaches the scriptSig‖scriptPubKey **concatenation** model as fact; ch02:511's own L3 says "They are never concatenated" (separate execution since 2010).
- **ch01:127** — "Genesis Block… five days earlier on January 3": the book itself dates the software release to January 9 (ch01:126), which is six days after Jan 3. **[R]**
- **ch01:400** — "the fee is always positive—miners would not include a zero-fee transaction" (zero-fee txs are consensus-valid and occasionally mined).
- **ch02:209,232** — "Satoshi disabled 16 opcodes"; appA's own Disabled list has **15** unique opcodes. **[R]** (internal count)
- **ch02:551–569** — P3 solution never answers its own exercise (both presented attacks admittedly fail; the chapter body at line 75 already had a working construction).
- **ch02:330–350** — §2.5.2 "Step-by-Step Execution" contains no execution steps — just a decorative diagram and "That's it. Three steps." — despite ch01:410 promising a step-by-step trace of this exact transaction. **[R]** (section content printed)
- **ch03:264 vs 335/269** — SIGHASH_NONE called "the rarest base sighash type by a wide margin"; the chapter's own table shows SINGLE at 2,385 vs NONE's 11,367, and line 269 calls SINGLE rarest.
- **ch03:337** — "the three ANYONECANPAY variants each see more use than their bare counterparts" — false for 0x81 vs 0x01 per the same table.
- **ch03:272** — SIGHASH_SINGLE bug: "anyone can forge a valid signature" (it's a replay of a published signature; the chapter's own H4 solution states it correctly).
- **ch03:613,623** — low-s enforcement credited to BIP 146, which was never activated (it's Core policy).
- **ch03:245 vs 599** — SIGHASH byte called "the last byte of every DER-encoded signature," directly contradicted at 599 ("appended outside the DER structure").
- **ch03:495** — `r = x_{k}G` equates a scalar with a curve point (line 484 has it right).
- **ch03:710–711** — "output 0's subscript" for what is the *previous* output's scriptPubKey.
- **ch03:530** — Satoshi's key tail ellipsized to `…f656b412`, dropping the final byte `a3` shown in the full hex above.
- **ch04:122,470** — P2PK vs P2PKH size comparison silently switches from uncompressed to compressed keys (like-for-like, P2PKH is bigger, not a saving).
- **ch04:420** — L5 presents the same 32 bytes twice as additive components ("exactly the y-coordinate removed, plus the 32-byte difference").
- **ch05:130,132** — opcode-count table counts P2PKH's push opcode but not P2PK's ("four additional opcodes" rests on inconsistent bookkeeping).
- **ch06:224** — exercise L5's fee answer requires an input value (25,605,948) stated nowhere in the book or specimen viewer.
- **ch07:218** — "keeps the algorithm O(n)… validates in constant time relative to n" — self-contradictory.
- **ch08:228,55** — OP_RETURN decode drops the backslash of `\o/` in "BIP141 \o/ Hello SegWit" (stated decode doesn't match the on-chain bytes).
- **ch09:158 vs 161** — "71 bytes rather than the maximum 72" vs the insight box's correct 71–73 (with SIGHASH byte) three lines later.
- **ch09:229** — "sends 100,000 sats (the full value of the input) to two outputs" — outputs get 89,500; 10,500 is fee, per the table below it.
- **ch09:190** — Bech32 ambiguous-character exclusion called "Not applicable" (Bech32 excludes 1/b/i/o).
- **ch10:214** — table says 254-byte scriptSig; on-chain and the same table's own total require 253.
- **ch10:316** — P1 describes a fixed-target search as costing 2^80 (that's the birthday/collision bound; a second-preimage is 2^160).
- **ch10:225** — "This limits bare multisig to 15-of-15" — the 520-byte push limit constrains **P2SH** multisig, not bare.
- **ch10:335–336** — "Taproot saves an additional 42%" computed by silently dropping one of the specimen's two outputs (~25% like-for-like).
- **ch11:206,214** — legacy P2SH 2-of-3 row recomputes to 371 B not 370 (a 105-byte redeem script needs OP_PUSHDATA1); the "23 or 35 vB" gap sentence contradicts the tables it cites (25/13 vB there).
- **ch12:472** — "even simpler than P2PK, where the witness needed both a signature and a public key" — P2PK spends with a signature only; describes P2PKH instead.
- **ch12:77** — `sig(k1+k2, m) = sig(k1,m)+sig(k2,m)` is false as an equation (needs shared nonce/challenge; also reuses k as private key vs nonce elsewhere).
- **ch12:82** — "the patent was still in force [in 2008]… The Schnorr patent expired in 2008" — self-contradiction in one paragraph.
- **ch12:549–560** — size table's components (1+72 sig, 108 witness) don't produce its own totals (which need a 71-byte sig / 107-byte witness); "42 bytes smaller" vs "−41 WU" three lines apart; also disagrees with ch11's 223 B/562 WU for the identical shape.
- **ch12:671** — invents a "10,000 non-push opcode limit" (conflates the 10,000-byte size limit with the 201-opcode limit).
- **ch13:935 + 1013–1015** — TapBranch summarized and "proved" as `H(sort(a,b) ‖ sort(a,b))` (pair hashed twice); the real construction hashes the sorted pair once — the chapter's own widget does it correctly.
- **ch13:140,738,793** — OP_CHECKSIGADD semantics wrong three ways: only an *empty* signature pushes/adds 0; a non-empty invalid signature aborts the script (the widget teaches continuation with 0).
- **ch13:724** — pop-order enumeration contradicts the file's own JS comment at 798.
- **ch13:89** — key-path witness discriminator stated as bare element count, ignoring the BIP 341 annex.
- **ch14:97 vs 127** — `fabe6d6d` called an RSK marker (it's generic AuxPoW merged-mining magic; the chapter itself puts RSK in the `RSKBLOCK:` OP_RETURN).
- **ch14:143,244** — witness nonce variable "without changing any transaction content" — recomputing the commitment changes the coinbase and Merkle root.
- **ch14:164** — coinbase maturity called an "absolute timelock" (the quoted code is depth-based/relative).
- **ch14:126** — "RSKBLOCK:<41-byte hash>" — the hash is 32 bytes; 41 is the whole payload.
- **ch14:85** — BIP 34 dated to block 227,835 (last v1 block) rather than enforcement at 227,931.
- **ch14:249** — "16.5 hours (100 blocks × 10 minutes)" = 16.7 h. **[R]**
- **ch15:91,327** — claims standard policy rejects non-zero-value OP_RETURN outputs (Core's dust check exempts unspendable scripts; they relay).
- **ch15:218** — "One 32-byte value, 32 WU on-chain" — output bytes are 4 WU/byte (≥128 WU), per the chapter's own table.
- **ch15:127** — "four stages" followed by a 3-row table.
- **ch15:233** — "the first NFT minted on any blockchain" (predated by Quantum on Namecoin 2014, Spells of Genesis 2015).
- **ch15:318 vs 361** — C2 invents an "8 bytes of tagged-commitment overhead" contradicted by the chapter's own specimen and solution.
- **ch15:365** — B2 calls the 80-byte limit "fixed" after §15.3.1 documents the raise to 100,000 in Core 30.0.
- **ch16:153** — "smallest block height where the sign-bit rule forces an extra byte is 8,388,608" — it's 128 (0x80 → `80 00`).
- **ch16:89,95** — nLockTime off-by-one ("could not be included in any block with height <709,631"), contradicting the chapter's own correct statement at line 129.
- **ch16:148** — 0x0DBBA003 stated as 230,498,307; it's 230,400,003. **[R]**
- **ch16:696 vs 746** — CSV widget announces "Five sub-checks," verdict says "All four… passed."
- **ch17:204,246,273** — TRUC child limit given as 10,000 vB; BIP 431 caps the child at 1,000 vB (invalidates exercise H4 as posed).
- **ch17:126** — "Version (4) + counts (3) + locktime (4)" = 11 labeled as 10 (counts are 2).
- **ch17:130** — witness components sum to 108, printed 107.
- **ch17:135** — 1-in/1-out P2WPKH called "~141 vB by the same accounting" (that accounting gives ~110; 141 needs two outputs).
- **ch17:122** — "recall §8.5" for content that is §8.6.
- **ch17:169** — feerate drifts from the specimen's fixed 3.55 to "3 sat/vB."
- **ch17:283** — 400,000-vB inscription used as an RBF example (exceeds the 100,000-vB standardness cap; couldn't sit in mempools).
- **ch18:149–163** — commitment tables: to_local 60M + to_remote 40M + 2×330-sat anchors > the 100,000,000-sat funding output, zero fee — an impossible transaction (anchors/fee come out of the funder's output per BOLT 3). **[R]** (sum)
- **ch18:483 vs 486** — cheat-EV formula "20M × P(no-tower)" contradicted by the correct "70M × P(success)" next paragraph.
- **ch18:982,985,973** — OP_CHECKMULTISIG m/n labels swapped throughout the timeout-path narration.
- **ch18:304,369** — "destroyed the validity" of a revoked commitment (revoked ≠ invalid — that's why penalties exist), plus off-by-N state numbering from the sparse array.
- **ch18:620** — race-simulator renders negative "blocks remaining" for late-detection scenarios and never declares Bob's CSV escape.
- **ch18:1543–1545** — anchor-CPFP solution mixes the 141-vB two-output figure with a described tx needing another input (and the anchor spend is P2WSH, not P2WPKH).
- **appA:175** — "Fail unless nLockTime top" — the ≥ operator was dropped in conversion (PDF has "nLockTime ≥ top").
- **appA:126** — claims oversized arithmetic *results* fail the script (only oversized numeric *inputs* do).
- **appA:53** — epigraph attributed to Satoshi Nakamoto appears in no known Satoshi writing (paraphrases the Bitcoin Wiki).
- **appA:188** — OP_SUCCESS listed as 187–254 only, omitting the other BIP 342 OP_SUCCESS ranges.
- **appF:238,711** — P2WSH dust threshold given as 294 sats (it's 330 — the page's own widget computes 330).
- **appF:93** — BIP 65 labeled a "Versionbits deployment" (it activated via IsSuperMajority, pre-BIP9).
- **appF:170,113** — invents a consensus version bound ("1 up to 2³¹−1") and a `TX_MIN_STANDARD_VERSION` constant presented as "reproduced from Bitcoin Core master."
- **appF:685** — "2018 — Full RBF signal enforcement" matches no real event (0.12=2016 opt-in; 24.0=2022 option; 28.0=2024 default).
- **appF:669** — "F2Pool's PriorityHash" appears fabricated; "Slush Pool's custom transactions" is not a documented named service.
- **appF:511 vs 239** — widget's simplified P2TR spend-cost yields 300-sat dust vs the table's 330.
- **appF:247, 243** — off-target cross-reference to appendix E; "every unspent output sits in node RAM forever" (chainstate is on-disk with a bounded cache).
- **appG:172,201** — witness data "between the inputs and outputs" — BIP 144 serializes it after the outputs, exactly as the file's own diagram five lines below shows. In the PDF too.
- **appG:272** — witness commitment called mandatory for every post-SegWit block (optional when no witness txs).
- **appG:191** — 3,982,336 bytes stated as "3.95 MB" (3.98). In the PDF too.
- **appD:686–690,794** — comment claims `62e907b1…` is the ch05 specimen pubkey's HASH160; the real HASH160 is `fc916f21…` and `62e907b1…` is the genesis address hash — the demo only "validates" via its fake lookup map.
- **appD:491–494** — the author's unresolved scratch work shipped in the code: `// weight = … = 1040??` / `// Actually Ch 8 says 878 WU. Let me compute:` with contradictory stripped-size values two lines apart. In the PDF too.
- **appD:495–503** — "Ch 8 specimen" test hardcodes both inputs and asserts a tautology, contradicting the section's "not from hardcoded estimates" claim.
- **appD:61** — "Combine Listings D.1–D.3 with any later listing" — the HTML has no listing captions (dropped in conversion), and following the instruction yields duplicate `fn main()` that won't compile.
- **appD:7** — meta promises "address derivation and signature verification" (neither exists) and "Production-quality" against the page's own "Not for Production" box.
- **appE:54 vs 176** — network "10²¹ times faster than a laptop" conflates absolute hashrate with the ratio (~10¹⁵–10¹⁶ per the page's own numbers).

## C. Conversion-pipeline laziness (HTML-only; the PDF renders these correctly)

The LaTeX→HTML conversion was never proofread. Recurring classes, all verified:

1. **Exercises/Solutions headings broken in 15 of 20 chapters.** Literal `<p>*Exercises</p>`/`<p>*Solutions</p>` (leaked `\section*`) in ch05, ch06, ch07, ch16, ch17, ch18, **ch19**; demoted bare `<p>Exercises</p>` in ch08, ch09, ch11, ch12, ch13, ch15, **ch20** (ch10 half-fixed). Same defect as frontmatter's 8 `*`-prefixed headings (`<p>*Preface</p>` etc.), all live on production.
2. **Flattened pipe-tables** (LaTeX tables rendered as `A | B | C` paragraphs, splitting 64-char hashes across pseudo-rows): ch01 ×3 areas (incl. the txid double-SHA table), ch02 ×13 lines, ch03:385–389, ch06 ×3 tables (both §6.5 execution traces + §6.7 size table).
3. **Unescaped `<placeholder>` tokens swallowed by the browser** (render as nothing): ch02:174,178,180,195,552,560 (`<pubkey2>`, `<pk2>`… — P2PKH template renders with the hash invisible); ch06:256 (`<push 22 bytes>`); ch16:845,847,926,928,929 (`<timeout>`, `<sender_pubkey>`, HTLC scripts lose their operands). appC:101–107 same pattern (renders by luck).
4. **Leaked LaTeX in visible text:** `itemize`/`enumerate` environment names + destroyed nesting (ch01:254–260, ch02:357–366); `<p>0.5cm</p>` ×2 (ch02:150,161 — a \vspace); `eq:ssig-size` label (ch07:256); `:checksigadd` (appA:192); `:txid` (appD:129); discretionary hyphens `\-` inside copyable addresses/hashes (ch05:370,372; ch06:197; ch09:305) — **anyone copying those values gets corrupted data**; `5.5%\ reduction` (ch01:483); `\cdot s` for `\cdots` (ch07:379) + flattened subscripts (ch07:385); `K.U.\ Leuven` (ch05:217); fused underscores (ch05:398, ch16:88).
5. **Dropped arrows/glyphs leaving jammed values:** ch01:448; ch02:159–160, 562–565; ch11:239, 299; ch16:934 ("A B C" routes); ch17:280 (dropped checkmarks); ch18:1508.
6. **Collapsed/mangled math:** ch12:646 (two display equations run together with an orphaned `\]` that can break KaTeX for the rest of the paragraph); ch12:641; ch06:265 (binomial → "32 = 3"); ch07:401 (1/4 → "14 weight"); ch07:275 (binomial → "nm", the audit's first find); unescaped `%` inside KaTeX swallowing percent signs (ch11:200–208, 241 — renders "−27" instead of "−27%").
7. **Mangled code:** ch02:301–303 (`BN_mul(\ | bn, …` for `&bn`).
8. **Broken meta tags:** ch08 + ch09 lines 7/9/16 — an anchor-injection pass ran over meta `content="…"` attributes, nesting quotes and breaking the head markup/social previews. Same root cause put literal HTML into a JS string rendered via textContent (ch11:134 — users see raw `<a href=…>` in the widget).
9. **Sentences split mid-clause into separate `<p>` tags:** ch01:449–451, 571–573; ch09:307–311 (broken list).
10. **Misc:** misnested `</strong></code>` (ch05:404, ch06:242); nested `<code><code>` (ch08:80,85); dead ternary `c.s ? "c0" : "c0"` (ch13:563); duplicated five-box evolution diagram pasted twice in ch02 (§2.6 and §2.8); duplicated Quantum Threat book plug in back-to-back chapters (ch03:543, ch04:312); truncated footnote text in title attributes (ch03:70,78,360); appB/appC "← Previous" links point to themselves; appB is titled "Calculator" but contains no calculator (zero form controls — static tables only).

## D. Site-level staleness

- **index.html:7,9,15,187** — says "**5** appendices" while listing 7 (A–G); also "Twenty-three demos" vs 24 cards.
- **frontmatter.html:9 + home.html:7,9** — "10 interactive tools" (23 exist); frontmatter's 8 `*`-headings (above).
- **home.html** — orphaned stale duplicate landing page still deployed (3 tool cards, no appendices, claims canonical for the root URL, root-escaping `../anyonecanpay-demo/` link that works only by browser clamping).

## E. PDF↔HTML parity

- **Part II opener (epigraph + ~200-word intro + timeline figure) exists only in the PDF** — verified absent from every HTML file; this accounts for the bulk of ch03's −1,353-word delta. Other part openers appear at least partially inside chapter Looking-Ahead sections; a part-by-part comparison wasn't completed.
- **ch03:413** — the "economically unbalanced" transition paragraph is PDF-only.
- **appG** — four prose additions are HTML-only (the witness-commitment consequence at :251, recombination cost at :265, etc.) plus the G.2 storage diagram; per the dual-format skill these should be ported to LaTeX.
- **appD delta resolved:** −822 words is pure extraction noise (printed code line numbers ≈757 words + running heads); no missing content. Only real gap: the nine "Listing D.x" captions were dropped from HTML.
- **ch19 +231 delta: uninvestigated** (agent rate-limited).

---

## Verification statement (per mandatory controls)

- **Commands run:** `grep -cE '^\\chapter(\[|\{)'` (27 ✓), `parity_scan.py` (exit 1, one triaged false positive), per-chapter word-count script (PDF text vs tag-stripped HTML), link/anchor checker (Python), `node -c` on every inline script block, `pdftotext` + build-log greps, `sed -n` prints of **every cited line quoted above**, Python recomputes for items marked [R], `curl` for live-site checks.
- **Assumptions:** PDF extraction adds ~3–7% word-count noise (headers/hyphenation); agents' on-chain and hash recomputations (mempool.space, Python) were not independently re-fetched; chapter agents capped at ~15 findings/chapter, so low-severity tails may be incomplete.
- **Falsification check:** any finding above can be checked by opening the cited file:line — every quote was printed from the file before inclusion; the [R] items can be falsified by recomputing the arithmetic (e.g. `python3 -c "print(0x0DBBA003)"`).
