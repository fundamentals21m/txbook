"""
Configuration for the txbook issue tracker.

29 audit units: 21 chapters (ch01-ch21) + 7 appendices (appA-appG) + 1
cross-cutting infra unit for deployment, OG tags, tool health, and
live-site checks.

`latex_line_range` is [start_line, end_line] inclusive in
bitcoin-transactions.tex. `null` means there is no corresponding LaTeX
chapter (a known audit finding).

Note the LaTeX/HTML chapter-number offset from ch11 onward: HTML split
Wrapped SegWit into its own ch11, so HTML ch12-ch20 map to LaTeX
chapters 11-19.
"""

from pathlib import Path

TRACKER_DIR = Path(__file__).parent
PROJECT_DIR = TRACKER_DIR.parent
DATA_DIR = TRACKER_DIR / "data"

LATEX_SOURCE = Path(
    "/Users/brianhirschfield/hermes/study-guides/drafts/"
    "bitcoin-transactions/bitcoin-transactions.tex"
)
HTML_ROOT = PROJECT_DIR
LIVE_SITE = "https://txbook.magicinternetmath.com"

PORT = 19246

DIMENSIONS = ["content", "parity", "links-tools", "ux-deploy"]

DIMENSION_COLORS = {
    "content":     "#ff7f50",
    "parity":      "#c084fc",
    "links-tools": "#60a5fa",
    "ux-deploy":   "#34d399",
}

CATEGORIES = {
    "content-math":      {"label": "Math",         "dimension": "content",     "color": "#f87171"},
    "content-protocol":  {"label": "Protocol",     "dimension": "content",     "color": "#fb923c"},
    "content-code":      {"label": "Code",         "dimension": "content",     "color": "#fbbf24"},
    "content-hex":       {"label": "Hex",          "dimension": "content",     "color": "#facc15"},
    "parity":            {"label": "Parity",       "dimension": "parity",      "color": "#c084fc"},
    "link-internal":     {"label": "Link (int)",   "dimension": "links-tools", "color": "#60a5fa"},
    "link-external":     {"label": "Link (ext)",   "dimension": "links-tools", "color": "#38bdf8"},
    "tool":              {"label": "Tool",         "dimension": "links-tools", "color": "#22d3ee"},
    "cross-ref":         {"label": "Cross-ref",    "dimension": "links-tools", "color": "#818cf8"},
    "ux-a11y":           {"label": "A11y",         "dimension": "ux-deploy",   "color": "#34d399"},
    "ux-katex":          {"label": "KaTeX",        "dimension": "ux-deploy",   "color": "#2dd4bf"},
    "ux-mobile":         {"label": "Mobile",       "dimension": "ux-deploy",   "color": "#14b8a6"},
    "deploy":            {"label": "Deploy",       "dimension": "ux-deploy",   "color": "#10b981"},
}

# UNIT MANIFEST
# key = unit id. 'latex_chapter' is 1-based LaTeX chapter number.
# 'latex_line_range' is computed from the raw grep of \chapter{ lines;
# end = line before next chapter - 1.
UNITS = {
    "ch01": {
        "title": "Ch. 1: The Raw Transaction",
        "html_file": "ch01.html",
        "latex_chapter": 1,
        "latex_line_range": [467, 1233],
        "order": 1,
        "kind": "chapter",
    },
    "ch02": {
        "title": "Ch. 2: The Script Machine",
        "html_file": "ch02.html",
        "latex_chapter": 2,
        "latex_line_range": [1234, 2225],
        "order": 2,
        "kind": "chapter",
    },
    "ch03": {
        "title": "Ch. 3: Hashing and Signing",
        "html_file": "ch03.html",
        "latex_chapter": 3,
        "latex_line_range": [2226, 3435],
        "order": 3,
        "kind": "chapter",
    },
    "ch04": {
        "title": "Ch. 4: Pay to Public Key (P2PK)",
        "html_file": "ch04.html",
        "latex_chapter": 4,
        "latex_line_range": [3436, 4101],
        "order": 4,
        "kind": "chapter",
    },
    "ch05": {
        "title": "Ch. 5: Pay to Public Key Hash (P2PKH)",
        "html_file": "ch05.html",
        "latex_chapter": 5,
        "latex_line_range": [4102, 4795],
        "order": 5,
        "kind": "chapter",
    },
    "ch06": {
        "title": "Ch. 6: Pay to Script Hash (P2SH)",
        "html_file": "ch06.html",
        "latex_chapter": 6,
        "latex_line_range": [4796, 5200],
        "order": 6,
        "kind": "chapter",
    },
    "ch07": {
        "title": "Ch. 7: Multisig: The m-of-n Threshold",
        "html_file": "ch07.html",
        "latex_chapter": 7,
        "latex_line_range": [5201, 5762],
        "order": 7,
        "kind": "chapter",
    },
    "ch08": {
        "title": "Ch. 8: Segregated Witness",
        "html_file": "ch08.html",
        "latex_chapter": 8,
        "latex_line_range": [5763, 6186],
        "order": 8,
        "kind": "chapter",
    },
    "ch09": {
        "title": "Ch. 9: P2WPKH: Native SegWit",
        "html_file": "ch09.html",
        "latex_chapter": 9,
        "latex_line_range": [6187, 6668],
        "order": 9,
        "kind": "chapter",
    },
    "ch10": {
        "title": "Ch. 10: P2WSH: SegWit Script Hash",
        "html_file": "ch10.html",
        "latex_chapter": 10,
        "latex_line_range": [6669, 7490],
        "order": 10,
        "kind": "chapter",
    },
    "ch11": {
        "title": "Ch. 11: Wrapped SegWit: The Backward-Compatible Bridge",
        "html_file": "ch11.html",
        "latex_chapter": None,
        "latex_line_range": None,
        "order": 11,
        "kind": "chapter",
        "note": "No corresponding LaTeX chapter. LaTeX Chapter~N refs for N>=11 are off-by-one vs HTML.",
    },
    "ch12": {
        "title": "Ch. 12: Taproot: P2TR and Schnorr Signatures",
        "html_file": "ch12.html",
        "latex_chapter": 11,
        "latex_line_range": [7491, 8178],
        "order": 12,
        "kind": "chapter",
    },
    "ch13": {
        "title": "Ch. 13: Tapscript: The Script Path",
        "html_file": "ch13.html",
        "latex_chapter": 12,
        "latex_line_range": [8179, 8998],
        "order": 13,
        "kind": "chapter",
    },
    "ch14": {
        "title": "Ch. 14: The Coinbase Transaction",
        "html_file": "ch14.html",
        "latex_chapter": 13,
        "latex_line_range": [8999, 9410],
        "order": 14,
        "kind": "chapter",
    },
    "ch15": {
        "title": "Ch. 15: OP_RETURN: Data on the Blockchain",
        "html_file": "ch15.html",
        "latex_chapter": 14,
        "latex_line_range": [9411, 9824],
        "order": 15,
        "kind": "chapter",
    },
    "ch16": {
        "title": "Ch. 16: Timelocks: Programming in Time",
        "html_file": "ch16.html",
        "latex_chapter": 15,
        "latex_line_range": [9825, 10263],
        "order": 16,
        "kind": "chapter",
    },
    "ch17": {
        "title": "Ch. 17: RBF and CPFP",
        "html_file": "ch17.html",
        "latex_chapter": 16,
        "latex_line_range": [10264, 10649],
        "order": 17,
        "kind": "chapter",
    },
    "ch18": {
        "title": "Ch. 18: Lightning Network",
        "html_file": "ch18.html",
        "latex_chapter": 17,
        "latex_line_range": [10650, 10998],
        "order": 18,
        "kind": "chapter",
    },
    "ch19": {
        "title": "Ch. 19: Ordinals and Inscriptions",
        "html_file": "ch19.html",
        "latex_chapter": 18,
        "latex_line_range": [10999, 11654],
        "order": 19,
        "kind": "chapter",
    },
    "ch20": {
        "title": "Ch. 20: Runes",
        "html_file": "ch20.html",
        "latex_chapter": 19,
        "latex_line_range": [11655, 12017],
        "order": 20,
        "kind": "chapter",
    },
    "ch21": {
        "title": "Ch. 21: SHRINCS with secp256k1 and P-521",
        "html_file": "ch21.html",
        "latex_chapter": 21,
        "latex_line_range": [12938, 13395],
        "order": 20.5,
        "kind": "chapter",
    },
    "appA": {
        "title": "Appendix A: Complete Opcode Reference",
        "html_file": "appA.html",
        "latex_chapter": "A",
        "latex_line_range": [12054, 12269],
        "order": 21,
        "kind": "appendix",
    },
    "appB": {
        "title": "Appendix B: Transaction Size Calculator",
        "html_file": "appB.html",
        "latex_chapter": "B",
        "latex_line_range": [12270, 12441],
        "order": 22,
        "kind": "appendix",
    },
    "appC": {
        "title": "Appendix C: Hex Parsing Cheat Sheet",
        "html_file": "appC.html",
        "latex_chapter": "C",
        "latex_line_range": [12442, 12625],
        "order": 23,
        "kind": "appendix",
    },
    "appD": {
        "title": "Appendix D: Rust Implementations",
        "html_file": "appD.html",
        "latex_chapter": "D",
        "latex_line_range": [12626, 13598],
        "order": 24,
        "kind": "appendix",
    },
    "appE": {
        "title": "Appendix E: Mining a Block",
        "html_file": "appE.html",
        "latex_chapter": "E",
        "latex_line_range": [14504, 14725],
        "order": 25,
        "kind": "appendix",
    },
    "appF": {
        "title": "Appendix F: Consensus vs. Relay Policy",
        "html_file": "appF.html",
        "latex_chapter": "F",
        "latex_line_range": [14726, 15051],
        "order": 26,
        "kind": "appendix",
    },
    "appG": {
        "title": "Appendix G: Selective Witness Pruning",
        "html_file": "appG.html",
        "latex_chapter": "G",
        "latex_line_range": [15052, 15219],
        "order": 27,
        "kind": "appendix",
    },
    "infra": {
        "title": "Infra: deployment, OG, tools, live site",
        "html_file": None,
        "latex_chapter": None,
        "latex_line_range": None,
        "order": 28,
        "kind": "infra",
    },
}

# Known interactive tools (for infra tool-health pass).
# Source: Phase-1 Explore of /Users/brianhirschfield/Claude/txbook/tools/.
TOOLS = [
    "dissector",
    "script-vm",
    "tx-validator",
    "ecdsa-signer",
    "redeem-script",
    "sighash-surgeon",
    "der-autopsy",
    "taproot-tree",
    "genesis-message",
    "hash160-pipeline",
    "address-pipeline",
    "first-p2pkh",
    "redeem-anatomy",
    "p2sh-address",
    "p2sh-evaluator",
    "timelock-decoder",
    "linear-scan",
    "runestone-decoder",
    "pruning-explained",
    "malleability",
]

# Tools that live outside tools/ (separate directory at repo root).
# Tool-health pass must probe each of these at its actual path.
STANDALONE_TOOLS = {
    "anyonecanpay-demo": "anyonecanpay-demo/index.html",
}

