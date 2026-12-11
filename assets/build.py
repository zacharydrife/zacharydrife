"""Build every profile graphic in light and dark variants.

    python3 assets/build.py

Design rules:
- Every statistic is copied verbatim from its primary source (see the APA 7
  "References" list in the README's "Why this work matters" block). Card source
  lines use the short author-date form of those entries, e.g. "SAMHSA (2026)".
- Base styles are the FINAL state; keyframes animate *from* the start state, so
  reduced-motion viewers (animation: none) still see the complete chart.
- Data colors were checked with a CVD/contrast validator against each surface.
- Text uses ink tokens, never data colors.
"""
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent

THEMES = {
    "dark": dict(
        bg0="#070b16", bg1="#0f172a", border="#334155", grid="#1e293b",
        ink="#f8fafc", ink2="#cbd5e1", muted="#94a3b8", faint="#64748b",
        track="#1e293b", gridline="#253247", kicker="#22d3ee",
        cyan="#0891b2", violet="#a855f7", ref="#475569",
        node="#e0e7ff", halo="#818cf8", glow=0.28,
        acc=("#22d3ee", "#818cf8", "#c084fc"),
        pill="#0b1220", pill_border="#334155",
    ),
    "light": dict(
        bg0="#ffffff", bg1="#f1f5f9", border="#cbd5e1", grid="#e2e8f0",
        ink="#0f172a", ink2="#334155", muted="#475569", faint="#64748b",
        track="#e2e8f0", gridline="#e2e8f0", kicker="#0e7490",
        cyan="#0891b2", violet="#9333ea", ref="#94a3b8",
        node="#4f46e5", halo="#818cf8", glow=0.14,
        acc=("#0891b2", "#6366f1", "#9333ea"),
        pill="#ffffff", pill_border="#cbd5e1",
    ),
}

SANS = 'ui-sans-serif, -apple-system, &quot;Segoe UI&quot;, Helvetica, Arial, sans-serif'
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
BASE_CSS = f"""
    .sans {{ font-family: {SANS}; }}
    .mono {{ font-family: {MONO}; }}
    .grow {{ transform-box: fill-box; transform-origin: left center; animation: grow 1.4s cubic-bezier(.2,.7,.2,1) both; }}
    .fade {{ animation: fade .8s ease-out both; }}
    @keyframes grow {{ from {{ transform: scaleX(0); }} }}
    @keyframes fade {{ from {{ opacity: 0; }} }}"""
NO_MOTION = "    @media (prefers-reduced-motion: reduce) { * { animation: none !important; } }"


def shell(t, w, h, tid, title, desc, body, css="", rx=18):
    a0, a1, a2 = t["acc"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="{tid}-t {tid}-d">
  <title id="{tid}-t">{title}</title>
  <desc id="{tid}-d">{desc}</desc>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg0"]}"/><stop offset="1" stop-color="{t["bg1"]}"/></linearGradient>
    <linearGradient id="acc" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{a0}"/><stop offset=".5" stop-color="{a1}"/><stop offset="1" stop-color="{a2}"/></linearGradient>
    <clipPath id="clip"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>
  </defs>
  <style>{BASE_CSS}
{css}
{NO_MOTION}
  </style>
  <g clip-path="url(#clip)">
    <rect width="{w}" height="{h}" fill="url(#bg)"/>
{body}
  </g>
  <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="none" stroke="{t["border"]}"/>
</svg>
'''


# ── Hero header ───────────────────────────────────────────────────────────────
def header(t):
    W, H = 1200, 320
    layers = [(850, [100, 160, 220]), (950, [70, 130, 190, 250]), (1050, [100, 160, 220]), (1135, [130, 190])]
    edges = [(x1, y1, x2, y2) for (x1, a), (x2, b) in zip(layers, layers[1:]) for y1 in a for y2 in b]
    e = "\n".join(f'    <line class="e" style="animation-delay:{(i * .37) % 3:.2f}s" x1="{a}" y1="{b}" x2="{c}" y2="{d}"/>'
                  for i, (a, b, c, d) in enumerate(edges))
    nodes, k = [], 0
    for x, ys in layers:
        for y in ys:
            nodes.append(f'    <circle class="halo" style="animation-delay:{(k * .45) % 4:.2f}s" cx="{x}" cy="{y}" r="11"/>'
                         f'<circle cx="{x}" cy="{y}" r="5" fill="{t["node"]}"/>')
            k += 1
    pts = " ".join(f"{i},{282 + 9 * math.sin(i / W * 12 * math.pi) + 5 * math.sin(i / W * 34 * math.pi + 1.3):.1f}"
                   for i in range(0, W + 1, 6))
    css = f"""    .e {{ stroke: url(#acc); stroke-width: 1.2; stroke-opacity: .55; stroke-dasharray: 3 9; animation: flow 3s linear infinite; }}
    .halo {{ fill: {t["halo"]}; opacity: .15; animation: pulse 4s ease-in-out infinite; }}
    .wave {{ fill: none; stroke: url(#acc); stroke-width: 2; stroke-dasharray: 1400 600; animation: trace 9s linear infinite; }}
    .cursor {{ animation: blink 1.1s steps(1) infinite; }}
    @keyframes flow {{ to {{ stroke-dashoffset: -48; }} }}
    @keyframes pulse {{ 0%,100% {{ opacity: .08; }} 50% {{ opacity: .45; }} }}
    @keyframes trace {{ to {{ stroke-dashoffset: -2000; }} }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}"""
    body = f'''    <defs><radialGradient id="glow" cx=".78" cy=".5" r=".45"><stop offset="0" stop-color="#6366f1" stop-opacity="{t["glow"]}"/><stop offset="1" stop-color="#6366f1" stop-opacity="0"/></radialGradient>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="{t["grid"]}"/></pattern></defs>
    <rect width="{W}" height="{H}" fill="url(#grid)" opacity=".7"/>
    <rect width="{W}" height="{H}" fill="url(#glow)"/>
{e}
{chr(10).join(nodes)}
    <polyline class="wave" points="{pts}" opacity=".7"/>
    <text class="mono" x="64" y="92" font-size="16" fill="{t["kicker"]}">~/behavioral-health-research<tspan class="cursor" fill="{t["acc"][2]}">_</tspan></text>
    <text class="sans" x="62" y="152" font-size="54" font-weight="700" fill="{t["ink"]}">Zachary D. Rife</text>
    <text class="sans" x="64" y="194" font-size="21" font-weight="600" fill="url(#acc)">Behavioral Health Research</text>
    <text class="mono" x="64" y="228" font-size="13" fill="{t["muted"]}">M.A. student, Clinical Mental Health Counseling · ORCID 0009-0002-1156-7064</text>'''
    return shell(t, W, H, "hdr", "Zachary D. Rife: Behavioral Health Research",
                 "Research hub for statistics in clinical mental health counseling and population mental health.", body, css)


# ── Stat cards ────────────────────────────────────────────────────────────────
CW, CH = 1200, 340


def kicker(t, txt):
    return f'    <rect width="{CW}" height="3" fill="url(#acc)"/>\n    <text class="mono" x="56" y="58" font-size="14" fill="{t["kicker"]}">{txt}</text>'


def stat_smi(t):
    dots = []
    for i in range(100):
        r, c = divmod(i, 10)
        x, y = 900 + c * 24, 70 + r * 24
        if i < 7:  # 6.9% ≈ 7 in 100
            dots.append(f'    <circle class="lit" style="animation-delay:{.6 + i * .18:.2f}s" cx="{x}" cy="{y}" r="8" fill="{t["violet"]}"/>')
        else:
            dots.append(f'    <circle cx="{x}" cy="{y}" r="8" fill="{t["track"]}"/>')
    bw = 640
    body = f'''{kicker(t, "// serious mental illness · U.S. adults 18+ · 2025")}
    <text class="sans" x="54" y="146" font-size="76" font-weight="700" fill="{t["ink"]}">18.2M</text>
    <text class="sans" x="300" y="112" font-size="20" fill="{t["ink2"]}">adults had a serious mental illness</text>
    <text class="sans" x="300" y="140" font-size="20" fill="{t["ink2"]}">in the past year: <tspan fill="{t["ink"]}" font-weight="700">6.9%</tspan> of all U.S. adults</text>
    <text class="sans" x="56" y="208" font-size="16" fill="{t["ink2"]}">Received mental health treatment</text>
    <text class="sans" x="{56 + bw}" y="208" font-size="16" font-weight="700" fill="{t["ink"]}" text-anchor="end">67.7%</text>
    <rect x="56" y="220" width="{bw}" height="16" rx="4" fill="{t["track"]}"/>
    <rect class="grow" style="animation-delay:.3s" x="56" y="220" width="{round(bw * .677)}" height="16" rx="4" fill="{t["cyan"]}"/>
    <text class="sans fade" style="animation-delay:1.4s" x="56" y="266" font-size="15" fill="{t["muted"]}">32.3% did not receive treatment · about 2 in 5 (7.8M) also had a substance use disorder</text>
{chr(10).join(dots)}
    <text class="sans" x="1008" y="322" font-size="14" fill="{t["muted"]}" text-anchor="middle">≈ 7 in every 100 adults</text>
    <text class="mono" x="56" y="316" font-size="12" fill="{t["faint"]}">source: SAMHSA (2026) · 2025 National Survey on Drug Use and Health</text>'''
    css = """    .lit { animation: pop .5s ease-out both; }
    @keyframes pop { from { opacity: 0; r: 2; } }"""
    return shell(t, CW, CH, "smi", "Serious mental illness among U.S. adults, 2025",
                 "18.2 million adults (6.9%) had a serious mental illness in 2025; 67.7% received mental health treatment; 7.8 million also had a substance use disorder. Source: SAMHSA (2026), 2025 National Survey on Drug Use and Health.",
                 body, css)


def stat_cannabis(t):
    x0, u = 400, 100
    X = lambda v: x0 + v * u
    rows = [("Never used (reference)", 1.0, None, None, t["ref"]),
            ("Daily use", 3.2, 2.2, 4.1, t["cyan"]),
            ("Daily use, high-potency (THC ≥ 10%)", 4.8, 2.5, 6.3, t["violet"])]
    p = []
    for k in range(8):
        p.append(f'    <line x1="{X(k)}" y1="112" x2="{X(k)}" y2="270" stroke="{t["gridline"]}"/>'
                 f'<text class="sans" x="{X(k)}" y="290" font-size="13" fill="{t["muted"]}" text-anchor="middle">{k}×</text>')
    for i, (lab, v, lo, hi, col) in enumerate(rows):
        y = 128 + i * 50
        p.append(f'    <text class="sans" x="{x0 - 16}" y="{y + 18}" font-size="16" fill="{t["ink2"]}" text-anchor="end">{lab}</text>')
        p.append(f'    <rect class="grow" style="animation-delay:{.2 + i * .25:.2f}s" x="{x0}" y="{y}" width="{v * u}" height="26" rx="4" fill="{col}"/>')
        if lo:
            p.append(f'    <g class="fade" style="animation-delay:{1.5 + i * .25:.2f}s" stroke="{t["ink"]}" stroke-width="2">'
                     f'<line x1="{X(lo)}" y1="{y + 13}" x2="{X(hi)}" y2="{y + 13}"/><line x1="{X(lo)}" y1="{y + 6}" x2="{X(lo)}" y2="{y + 20}"/>'
                     f'<line x1="{X(hi)}" y1="{y + 6}" x2="{X(hi)}" y2="{y + 20}"/></g>')
        p.append(f'    <text class="sans fade" style="animation-delay:{1.5 + i * .25:.2f}s" x="{(X(hi) if hi else X(v)) + 12}" y="{y + 19}" font-size="17" font-weight="700" fill="{t["ink"]}">{v:.1f}×</text>')
    p.append(f'    <line x1="{X(1)}" y1="106" x2="{X(1)}" y2="272" stroke="{t["muted"]}" stroke-width="1.5" stroke-dasharray="4 4"/>')
    body = f'''{kicker(t, "// cannabis use × first-episode psychosis")}
    <text class="sans" x="56" y="90" font-size="24" font-weight="700" fill="{t["ink"]}">Daily high-potency cannabis use: nearly 5× the odds of a psychotic disorder</text>
{chr(10).join(p)}
    <text class="mono" x="56" y="312" font-size="12" fill="{t["faint"]}">source: Di Forti et al. (2019) · EU-GEI case-control, 901 cases / 1,237 controls, 11 sites</text>
    <text class="mono" x="56" y="328" font-size="12" fill="{t["faint"]}">adjusted odds ratios vs. never-users · whiskers = 95% CI · association, not proof of causation</text>'''
    return shell(t, CW, CH, "can", "Cannabis use and odds of psychotic disorder",
                 "Adjusted odds ratios versus never-users: daily use 3.2 (95% CI 2.2–4.1); daily high-potency use 4.8 (95% CI 2.5–6.3). Source: Di Forti et al. (2019).",
                 body)


def stat_scz(t):
    x0, u = 200, 26
    X = lambda v: x0 + v * u
    p = []
    for k in (0, 5, 10, 15, 20):
        p.append(f'    <line x1="{X(k)}" y1="150" x2="{X(k)}" y2="262" stroke="{t["gridline"]}"/>'
                 f'<text class="sans" x="{X(k)}" y="282" font-size="13" fill="{t["muted"]}" text-anchor="middle">{k}%</text>')
    for i, (lab, v, txt) in enumerate((("Males", 15, "15%"), ("Females", 4, "~4%"))):
        y = 164 + i * 50
        p.append(f'    <text class="sans" x="{x0 - 16}" y="{y + 19}" font-size="17" fill="{t["ink2"]}" text-anchor="end">{lab}</text>')
        p.append(f'    <rect class="grow" style="animation-delay:{.2 + i * .3:.2f}s" x="{x0}" y="{y}" width="{v * u}" height="28" rx="4" fill="{t["cyan"]}"/>')
        p.append(f'    <text class="sans fade" style="animation-delay:{1.3 + i * .3:.2f}s" x="{X(v) + 12}" y="{y + 20}" font-size="17" font-weight="700" fill="{t["ink"]}">{txt}</text>')
    body = f'''{kicker(t, "// cannabis use disorder × schizophrenia · Denmark")}
    <text class="sans" x="56" y="92" font-size="24" font-weight="700" fill="{t["ink"]}">Share of schizophrenia cases attributable to cannabis use disorder (CUD)</text>
    <text class="sans" x="56" y="122" font-size="16" fill="{t["muted"]}">Population attributable risk fraction, 2021 · nationwide registers, 6.9M people</text>
{chr(10).join(p)}
    <line x1="800" y1="150" x2="800" y2="280" stroke="{t["border"]}"/>
    <text class="sans fade" style="animation-delay:1.8s" x="840" y="208" font-size="64" font-weight="700" fill="{t["ink"]}">≈ 1 in 5</text>
    <text class="sans fade" style="animation-delay:2.1s" x="842" y="240" font-size="16" fill="{t["ink2"]}">schizophrenia cases among young men</text>
    <text class="sans fade" style="animation-delay:2.1s" x="842" y="262" font-size="16" fill="{t["ink2"]}">might be prevented by averting CUD*</text>
    <text class="mono" x="56" y="322" font-size="12" fill="{t["faint"]}">source: Hjorthøj et al. (2023) · *assuming causality, as the authors state</text>'''
    return shell(t, CW, CH, "scz", "Schizophrenia cases attributable to cannabis use disorder, Denmark",
                 "In 2021, 15% of schizophrenia cases among males and about 4% among females were attributable to cannabis use disorder. Source: Hjorthøj et al. (2023).",
                 body)


# ── Nav pills (each one is its own linked image) ─────────────────────────────
NAV = [("research", "Research", "01"), ("outputs", "Outputs", "02"), ("methods", "Methods", "03"),
       ("education", "Education", "04"), ("service", "Service", "05"), ("contact", "Contact", "06")]


def pill(t, label, num):
    w = 44 + int(len(label) * 7.9) + 22
    h = 40
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">
  <defs><linearGradient id="acc" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t["acc"][0]}"/><stop offset="1" stop-color="{t["acc"][2]}"/></linearGradient></defs>
  <rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="{h / 2 - 1}" fill="{t["pill"]}" stroke="{t["pill_border"]}" stroke-width="1.5"/>
  <text x="20" y="25" font-family="{MONO}" font-size="12" fill="url(#acc)" font-weight="700">{num}</text>
  <text x="44" y="25.5" font-family="{SANS}" font-size="15" font-weight="600" fill="{t["ink"]}">{label}</text>
</svg>
'''


def top_pill(t):
    w, h = 112, 32
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Back to top">
  <rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="{h / 2 - 1}" fill="{t["pill"]}" stroke="{t["pill_border"]}" stroke-width="1.5"/>
  <path d="M18 19 L23 13 L28 19" fill="none" stroke="{t["kicker"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <text x="38" y="21" font-family="{SANS}" font-size="13" font-weight="600" fill="{t["ink2"]}">Back to top</text>
</svg>
'''


# ── Methods pipeline (replaces the Mermaid flowchart) ────────────────────────
PIPELINE = [
    ("01", "Question", ("Stated before", "touching the data"),
     '<circle cx="18" cy="18" r="14"/><path d="M13.5 14a4.6 4.6 0 0 1 9 1.2c0 3-4.5 3.6-4.5 6.3"/><path d="M18 26.5v.1"/>'),
    ("02", "Data", ("Public or", "de-identified only"),
     '<ellipse cx="18" cy="9" rx="12" ry="4.5"/><path d="M6 9v18c0 2.5 5.4 4.5 12 4.5s12-2 12-4.5V9"/>'
     '<path d="M6 18c0 2.5 5.4 4.5 12 4.5s12-2 12-4.5"/>'),
    ("03", "Analysis", ("Reproducible code", "in R and Python"),
     '<path d="M11 10l-8 8 8 8M25 10l8 8-8 8"/><path d="M21 6l-6 24"/>'),
    ("04", "Review", ("Limitations and", "small cells checked"),
     '<circle cx="15.5" cy="15.5" r="10.5"/><path d="M23.5 23.5L32 32"/><path d="M11 15.5l3.2 3.2 6-6"/>'),
    ("05", "Release", ("Archived on Zenodo", "with a citable DOI"),
     '<path d="M18 23V5M11 12l7-7 7 7"/><path d="M5 22v6a3 3 0 0 0 3 3h20a3 3 0 0 0 3-3v-6"/>'),
]


def pipeline(t):
    W, H, m, gap = 1200, 236, 32, 44
    cw = (W - 2 * m - gap * (len(PIPELINE) - 1)) / len(PIPELINE)
    ch, cy = 176, 30
    parts = []
    for i, (num, title, sub, glyph) in enumerate(PIPELINE):
        x = m + i * (cw + gap)
        parts.append(f'''    <g class="fade" style="animation-delay:{i * .12:.2f}s">
      <rect x="{x:.1f}" y="{cy}" width="{cw:.1f}" height="{ch}" rx="14" fill="{t["pill"]}" stroke="{t["border"]}"/>
      <text class="mono" x="{x + 20:.1f}" y="{cy + 34}" font-size="13" font-weight="700" fill="url(#acc)">{num}</text>
      <g transform="translate({x + cw - 56:.1f} {cy + 16})" fill="none" stroke="url(#acc)" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{glyph}</g>
      <text class="sans" x="{x + 20:.1f}" y="{cy + 92}" font-size="21" font-weight="700" fill="{t["ink"]}">{title}</text>
      <text class="sans" x="{x + 20:.1f}" y="{cy + 122}" font-size="14" fill="{t["muted"]}">{sub[0]}</text>
      <text class="sans" x="{x + 20:.1f}" y="{cy + 142}" font-size="14" fill="{t["muted"]}">{sub[1]}</text>
    </g>''')
        if i < len(PIPELINE) - 1:
            ax, ay = x + cw + 8, cy + ch / 2
            tip = ax + gap - 16
            # Solid stroke: a bounding-box gradient on a zero-height line renders nothing.
            parts.append(f'    <line class="flow" stroke="{t["acc"][1]}" x1="{ax:.1f}" y1="{ay}" x2="{tip - 4:.1f}" y2="{ay}"/>'
                         f'<path d="M{tip - 6:.1f} {ay - 5} L{tip:.1f} {ay} L{tip - 6:.1f} {ay + 5}" fill="none" '
                         f'stroke="{t["acc"][1]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    css = ("    .flow { stroke-width: 2; stroke-dasharray: 4 5; animation: flow 1.6s linear infinite; }\n"
           "    @keyframes flow { to { stroke-dashoffset: -18; } }")
    steps = "; ".join(f"{n} {ti}: {a} {b}" for n, ti, (a, b), _ in PIPELINE)
    return shell(t, W, H, "pipe", "Research workflow", f"Five steps in order. {steps}.", "\n".join(parts), css)


# ── Output icons (one tile per kind of output, used in the README Outputs list) ──
OUTPUT_GLYPHS = {
    # Working paper: a page with a folded corner, text lines, and a small bar chart.
    "paper": '<path d="M22 14h15l9 9v27a2 2 0 0 1-2 2H22a2 2 0 0 1-2-2V16a2 2 0 0 1 2-2z"/><path d="M37 14v9h9"/>'
             '<path d="M25 29h13M25 34h16"/><path d="M27 47v-5M32 47v-8M37 47v-3M42 47v-6"/>',
    # Software: a calendar with a check, matching the Check-in Tracker mark.
    "software": '<rect x="17" y="19" width="30" height="27" rx="4"/><path d="M17 27h30M24 15v7M40 15v7"/>'
                '<path d="M25 37l4.5 4.5L39 32"/>',
    # Dataset: a stacked cylinder.
    "dataset": '<ellipse cx="32" cy="19" rx="13" ry="5"/><path d="M19 19v26c0 2.8 5.8 5 13 5s13-2.2 13-5V19"/>'
               '<path d="M19 28c0 2.8 5.8 5 13 5s13-2.2 13-5M19 37c0 2.8 5.8 5 13 5s13-2.2 13-5"/>',
}
OUTPUT_LABELS = {"paper": "Working paper", "software": "Software", "dataset": "Dataset"}


def output_icon(t, kind):
    a0, a1, a2 = t["acc"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64" role="img" aria-label="{OUTPUT_LABELS[kind]}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg0"]}"/><stop offset="1" stop-color="{t["bg1"]}"/></linearGradient>
    <linearGradient id="acc" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a0}"/><stop offset=".5" stop-color="{a1}"/><stop offset="1" stop-color="{a2}"/></linearGradient>
  </defs>
  <rect x=".75" y=".75" width="62.5" height="62.5" rx="15" fill="url(#bg)" stroke="{t["border"]}" stroke-width="1.5"/>
  <g fill="none" stroke="url(#acc)" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">{OUTPUT_GLYPHS[kind]}</g>
</svg>
'''


def main():
    (ROOT / "nav").mkdir(exist_ok=True)
    (ROOT / "outputs").mkdir(exist_ok=True)
    for mode, t in THEMES.items():
        for name, fn in (("header", header), ("stat-smi", stat_smi), ("stat-cannabis", stat_cannabis), ("stat-schizophrenia", stat_scz),
                         ("methods-pipeline", pipeline)):
            (ROOT / f"{name}-{mode}.svg").write_text(fn(t))
        for slug, label, num in NAV:
            (ROOT / "nav" / f"{slug}-{mode}.svg").write_text(pill(t, label, num))
        (ROOT / "nav" / f"top-{mode}.svg").write_text(top_pill(t))
        for kind in OUTPUT_GLYPHS:
            (ROOT / "outputs" / f"{kind}-{mode}.svg").write_text(output_icon(t, kind))
    print("built", len(list(ROOT.rglob("*.svg"))), "svgs")


if __name__ == "__main__":
    main()
