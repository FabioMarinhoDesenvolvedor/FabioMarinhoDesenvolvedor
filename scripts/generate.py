#!/usr/bin/env python3
"""Generate Connections Hub-styled GitHub profile SVGs using public GitHub data only.
Pure Python standard library — no external fonts, scripts, or foreignObject."""
import argparse
import html
import json
import os
import time
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
USER = "FabioMarinhoDesenvolvedor"

# Official Connections Hub palette (tokens.css)
NAVY_DEEP = "#0C1829"
NAVY_MID = "#132642"
NAVY = "#183255"
CARD_BG = "#0A1423"
TERRACOTTA = "#C16042"
TERRACOTTA_HI = "#D97556"
SAND = "#E8D8C5"
OFF_WHITE = "#F8F6F0"
MIST = "#CCD6DB"
SLATE = "#8FA1B5"
EMERALD = "#34D399"

LANG_COLORS = {
    "TypeScript": "#3B82F6",
    "JavaScript": "#EAB308",
    "HTML": "#D97556",
    "Ruby": "#E11D48",
    "CSS": "#A78BFA",
    "Rust": "#F97316",
    "Python": "#22C55E",
    "Shell": "#14B8A6",
    "Dockerfile": "#38BDF8",
    "SCSS": "#EC4899",
}


def api(path: str):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "fabio-profile",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if os.getenv("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    for attempt in range(3):
        try:
            req = urllib.request.Request("https://api.github.com" + path, headers=headers)
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.load(r)
        except Exception:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def collect():
    user = api("/users/" + USER)
    repos = []
    page = 1
    while True:
        batch = api(f"/users/{USER}/repos?type=owner&per_page=100&page={page}")
        repos.extend(r for r in batch if not r["private"])
        if len(batch) < 100:
            break
        page += 1
    langs = Counter()
    for repo in repos:
        if not repo["fork"] and repo["name"] != USER:
            langs.update(api(f"/repos/{USER}/{repo['name']}/languages"))
    return dict(
        updated=datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        repos=len(repos),
        stars=sum(r["stargazers_count"] for r in repos if not r["fork"]),
        followers=user["followers"],
        following=user["following"],
        languages=dict(langs.most_common()),
    )


def esc(val) -> str:
    return html.escape(str(val))


def top_languages(data: dict, limit: int = 5):
    langs = data.get("languages") or {}
    total = sum(langs.values())
    if not total:
        return []
    items = list(langs.items())[:limit]
    return [(k, v / total * 100.0, LANG_COLORS.get(k, SLATE)) for k, v in items]


def lang_bar_svg(items, x: float, y: float, w: float, h: float, clip_id: str) -> str:
    if not items:
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="{NAVY}"/>'
    parts = [
        f'<defs><clipPath id="{clip_id}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}"/></clipPath></defs>',
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="#172A45"/>',
        f'<g clip-path="url(#{clip_id})">',
    ]
    total_pct = sum(p for _, p, _ in items)
    cursor = x
    gap = 2.0
    usable_w = max(0.0, w - gap * max(0, len(items) - 1))
    for i, (_, pct, color) in enumerate(items):
        seg_w = usable_w * (pct / total_pct) if total_pct else 0
        if i == len(items) - 1:
            seg_w = max(seg_w, (x + w) - cursor)
        parts.append(f'<rect x="{cursor:.1f}" y="{y}" width="{max(seg_w, 2.0):.1f}" height="{h}" fill="{color}"/>')
        cursor += seg_w + gap
    parts.append("</g>")
    return "\n  ".join(parts)


def logo_mark_svg(cx: float, cy: float, r: float = 10.5) -> str:
    """Minimal geometric Connections Hub-inspired open C-ring + terracotta accent dot."""
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{TERRACOTTA_HI}" '
        f'stroke-width="2.8" stroke-dasharray="47 22" stroke-dashoffset="-8" stroke-linecap="round"/>'
        f'<circle cx="{cx + r * 0.62:.1f}" cy="{cy}" r="2.3" fill="{SAND}"/>'
    )


def render_desktop(data: dict) -> str:
    w, h = 1040, 444
    langs = top_languages(data, limit=4)
    sans = "Segoe UI, -apple-system, BlinkMacSystemFont, Inter, Arial, sans-serif"
    mono = "JetBrains Mono, Cascadia Code, Consolas, DejaVu Sans Mono, monospace"

    # Blueprint drafting grid lines
    grid = []
    for gx in range(64, w, 64):
        grid.append(f'<line x1="{gx}" y1="54" x2="{gx}" y2="{h}" stroke="{MIST}" stroke-opacity="0.045"/>')
    for gy in range(118, h, 64):
        grid.append(f'<line x1="0" y1="{gy}" x2="{w}" y2="{gy}" stroke="{MIST}" stroke-opacity="0.045"/>')

    # Stack bento cards (2x2 on left)
    stack_cards = [
        ("01 · FRONT-END", "React 19 · Next.js 16 · Vite", "Tailwind CSS · TanStack Query · Three.js"),
        ("02 · BACK-END", "Node.js 22 · NestJS · Fastify", "Prisma · Zod · REST · OpenAPI · RBAC"),
        ("03 · DATA & CLOUD", "PostgreSQL · SQL Server · SQLite", "Docker · Linux · Proxmox · AWS S3"),
        ("04 · MULTI-STACK & AI", "Rust · Tauri 2 · Python · Rails", "Playwright E2E · Agentic Workflows · MCP"),
    ]
    bento_svg = []
    for idx, (label, line1, line2) in enumerate(stack_cards):
        col = idx % 2
        row = idx // 2
        bx = 34 + col * 288
        by = 232 + row * 88
        bento_svg.append(
            f'<rect x="{bx}" y="{by}" width="274" height="76" rx="10" fill="{CARD_BG}" fill-opacity="0.78" '
            f'stroke="{MIST}" stroke-opacity="0.14"/>'
            f'<rect x="{bx}" y="{by + 14}" width="3" height="16" rx="1.5" fill="{TERRACOTTA_HI}"/>'
            f'<text x="{bx + 14}" y="{by + 26}" font-family="{mono}" font-size="10.5" font-weight="600" '
            f'letter-spacing="1.2" fill="{SAND}">{esc(label)}</text>'
            f'<text x="{bx + 14}" y="{by + 47}" font-family="{sans}" font-size="12.5" font-weight="600" '
            f'fill="{OFF_WHITE}">{esc(line1)}</text>'
            f'<text x="{bx + 14}" y="{by + 64}" font-family="{sans}" font-size="11.2" '
            f'fill="{SLATE}">{esc(line2)}</text>'
        )

    # Right column: 2x2 Production Footprint cards
    metrics = [
        ("2,000+", "Automated & E2E tests"),
        ("385+", "Production REST endpoints"),
        ("980+", "SQL tables modeled & mapped"),
        ("C1", "Advanced English · Remote"),
    ]
    metric_svg = []
    for idx, (num, sub) in enumerate(metrics):
        col = idx % 2
        row = idx // 2
        mx = 640 + col * 188
        my = 104 + row * 80
        metric_svg.append(
            f'<rect x="{mx}" y="{my}" width="176" height="68" rx="10" fill="{CARD_BG}" fill-opacity="0.78" '
            f'stroke="{MIST}" stroke-opacity="0.14"/>'
            f'<text x="{mx + 14}" y="{my + 33}" font-family="{sans}" font-size="22" font-weight="700" '
            f'letter-spacing="-0.4" fill="{OFF_WHITE}">{esc(num)}</text>'
            f'<text x="{mx + 14}" y="{my + 53}" font-family="{sans}" font-size="10.8" '
            f'fill="{SLATE}">{esc(sub)}</text>'
        )

    # Language legend (2x2 below bar)
    lang_legend = []
    for idx, (lname, pct, color) in enumerate(langs):
        col = idx % 2
        row = idx // 2
        lx = 654 + col * 176
        ly = 349 + row * 24
        lang_legend.append(
            f'<circle cx="{lx + 5}" cy="{ly - 4}" r="4" fill="{color}"/>'
            f'<text x="{lx + 16}" y="{ly}" font-family="{sans}" font-size="11.8" font-weight="600" fill="{OFF_WHITE}">{esc(lname)}</text>'
            f'<text x="{lx + 152}" y="{ly}" text-anchor="end" font-family="{mono}" font-size="11" fill="{SLATE}">{pct:.1f}%</text>'
        )

    bar_svg = lang_bar_svg(langs, 654, 316, 336, 10, "lang-clip-desktop")

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
  <title id="title">Fabio Marinho — Mid-Level Full-Stack Software Engineer</title>
  <desc id="desc">Connections Hub styled developer profile banner for Fabio Marinho featuring core stack, production metrics, and public GitHub language breakdown.</desc>
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{NAVY_DEEP}"/>
      <stop offset="55%" stop-color="{NAVY_MID}"/>
      <stop offset="100%" stop-color="#0E1D33"/>
    </linearGradient>
    <radialGradient id="glow" cx="86%" cy="14%" r="52%">
      <stop offset="0%" stop-color="{TERRACOTTA}" stop-opacity="0.22"/>
      <stop offset="60%" stop-color="{TERRACOTTA}" stop-opacity="0.04"/>
      <stop offset="100%" stop-color="{TERRACOTTA}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glow-blue" cx="12%" cy="88%" r="48%">
      <stop offset="0%" stop-color="#3B82F6" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#3B82F6" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="card-clip"><rect width="{w}" height="{h}" rx="16"/></clipPath>
  </defs>

  <g clip-path="url(#card-clip)">
    <rect width="{w}" height="{h}" fill="url(#bg)"/>
    <rect width="{w}" height="{h}" fill="url(#glow)"/>
    <rect width="{w}" height="{h}" fill="url(#glow-blue)"/>
    {"".join(grid)}

    <!-- Top Chrome Bar -->
    <rect width="{w}" height="54" fill="{CARD_BG}" fill-opacity="0.55"/>
    <line x1="0" y1="54" x2="{w}" y2="54" stroke="{MIST}" stroke-opacity="0.14"/>
    {logo_mark_svg(44, 27, 9.5)}
    <text x="64" y="31" font-family="{mono}" font-size="12" font-weight="600" letter-spacing="1.4" fill="{OFF_WHITE}">CONNECTIONS HUB</text>
    <text x="206" y="31" font-family="{mono}" font-size="11.5" fill="{SLATE}">/  @{USER}</text>

    <!-- Status Pill -->
    <rect x="668" y="13" width="336" height="28" rx="14" fill="{NAVY}" fill-opacity="0.85" stroke="{MIST}" stroke-opacity="0.2"/>
    <circle cx="685" cy="27" r="4" fill="{EMERALD}"/>
    <text x="698" y="31" font-family="{mono}" font-size="10.8" font-weight="600" letter-spacing="0.6" fill="{OFF_WHITE}">OPEN TO FULL-STACK ROLES · SÃO PAULO, BR</text>

    <!-- Vertical Architectural Divider -->
    <line x1="618" y1="74" x2="618" y2="404" stroke="{MIST}" stroke-opacity="0.14"/>

    <!-- Left Hero Identity -->
    <text x="34" y="114" font-family="{sans}" font-size="38" font-weight="700" letter-spacing="-0.8" fill="{OFF_WHITE}">Fabio Marinho<tspan fill="{TERRACOTTA_HI}">.</tspan></text>
    <text x="34" y="142" font-family="{sans}" font-size="15.5" font-weight="600" fill="{SAND}">Mid-Level Full-Stack Software Engineer  ·  AI-Assisted Engineering</text>
    <text x="34" y="172" font-family="{sans}" font-size="13" fill="{MIST}" fill-opacity="0.9">Building production platforms end-to-end with TypeScript, React, Next.js, Node.js &amp; PostgreSQL.</text>
    <text x="34" y="192" font-family="{sans}" font-size="13" fill="{SLATE}">Spec-driven AI agent workflows · Security-first RBAC &amp; migrations · Automated E2E verification.</text>
    <line x1="34" y1="212" x2="596" y2="212" stroke="{MIST}" stroke-opacity="0.12"/>

    <!-- Stack Bento Grid -->
    {"".join(bento_svg)}

    <!-- Right Column: Production Footprint -->
    <text x="640" y="91" font-family="{mono}" font-size="10.8" font-weight="600" letter-spacing="1.6" fill="{SAND}">PRODUCTION FOOTPRINT</text>
    {"".join(metric_svg)}

    <!-- Right Column: Public GitHub Languages Card -->
    <rect x="640" y="274" width="364" height="122" rx="10" fill="{CARD_BG}" fill-opacity="0.78" stroke="{MIST}" stroke-opacity="0.14"/>
    <text x="654" y="298" font-family="{mono}" font-size="10.5" font-weight="600" letter-spacing="1.4" fill="{SAND}">PUBLIC CODEBASE · GITHUB LINGUIST</text>
    {bar_svg}
    {"".join(lang_legend)}

    <!-- Bottom Hairline Footer -->
    <line x1="34" y1="414" x2="{w - 34}" y2="414" stroke="{MIST}" stroke-opacity="0.12"/>
    <text x="34" y="432" font-family="{mono}" font-size="10.5" fill="{SLATE}">connectionshub.com.br  ·  linkedin.com/in/fabiomarinhodesenvolvedor</text>
    <text x="{w - 34}" y="432" text-anchor="end" font-family="{mono}" font-size="10.5" fill="{SLATE}">{data['repos']} public repos  ·  synced {esc(data['updated'])} UTC</text>
  </g>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="15.5" fill="none" stroke="{MIST}" stroke-opacity="0.22" stroke-width="1.5"/>
</svg>
'''


def render_mobile(data: dict) -> str:
    w, h = 400, 628
    langs = top_languages(data, limit=4)
    sans = "Segoe UI, -apple-system, BlinkMacSystemFont, Inter, Arial, sans-serif"
    mono = "JetBrains Mono, Cascadia Code, Consolas, DejaVu Sans Mono, monospace"

    stack_cards = [
        ("01 · FRONT-END", "React 19 · Next.js 16 · Vite · Tailwind · Three.js"),
        ("02 · BACK-END", "Node.js 22 · NestJS · Fastify · Prisma · REST / RBAC"),
        ("03 · DATA & CLOUD", "PostgreSQL · SQL Server · SQLite · Docker · Linux · S3"),
        ("04 · MULTI-STACK & AI", "Rust/Tauri · Python · Rails · Playwright · AI Agents"),
    ]
    bento_svg = []
    for idx, (label, line1) in enumerate(stack_cards):
        by = 202 + idx * 54
        bento_svg.append(
            f'<rect x="20" y="{by}" width="360" height="46" rx="9" fill="{CARD_BG}" fill-opacity="0.8" '
            f'stroke="{MIST}" stroke-opacity="0.14"/>'
            f'<rect x="20" y="{by + 10}" width="3" height="26" rx="1.5" fill="{TERRACOTTA_HI}"/>'
            f'<text x="32" y="{by + 20}" font-family="{mono}" font-size="9.5" font-weight="600" letter-spacing="1.1" fill="{SAND}">{esc(label)}</text>'
            f'<text x="32" y="{by + 37}" font-family="{sans}" font-size="11.5" font-weight="600" fill="{OFF_WHITE}">{esc(line1)}</text>'
        )

    metrics = [
        ("2,000+", "Automated & E2E tests"),
        ("385+", "Prod REST endpoints"),
        ("980+", "SQL tables mapped"),
        ("C1", "Advanced English"),
    ]
    metric_svg = []
    for idx, (num, sub) in enumerate(metrics):
        col = idx % 2
        row = idx // 2
        mx = 20 + col * 184
        my = 428 + row * 54
        metric_svg.append(
            f'<rect x="{mx}" y="{my}" width="176" height="46" rx="9" fill="{CARD_BG}" fill-opacity="0.8" '
            f'stroke="{MIST}" stroke-opacity="0.14"/>'
            f'<text x="{mx + 12}" y="{my + 23}" font-family="{sans}" font-size="16" font-weight="700" fill="{OFF_WHITE}">{esc(num)}</text>'
            f'<text x="{mx + 12}" y="{my + 38}" font-family="{sans}" font-size="10.2" fill="{SLATE}">{esc(sub)}</text>'
        )

    bar_svg = lang_bar_svg(langs, 32, 560, 336, 9, "lang-clip-mobile")
    legend = "   ·   ".join(f"{k} {p:.0f}%" for k, p, _ in langs)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title-m desc-m">
  <title id="title-m">Fabio Marinho — Mid-Level Full-Stack Software Engineer</title>
  <desc id="desc-m">Mobile profile banner for Fabio Marinho.</desc>
  <defs>
    <linearGradient id="bg-m" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{NAVY_DEEP}"/>
      <stop offset="60%" stop-color="{NAVY_MID}"/>
      <stop offset="100%" stop-color="#0E1D33"/>
    </linearGradient>
    <radialGradient id="glow-m" cx="85%" cy="10%" r="55%">
      <stop offset="0%" stop-color="{TERRACOTTA}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{TERRACOTTA}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="card-clip-m"><rect width="{w}" height="{h}" rx="14"/></clipPath>
  </defs>

  <g clip-path="url(#card-clip-m)">
    <rect width="{w}" height="{h}" fill="url(#bg-m)"/>
    <rect width="{w}" height="{h}" fill="url(#glow-m)"/>

    <rect width="{w}" height="46" fill="{CARD_BG}" fill-opacity="0.58"/>
    <line x1="0" y1="46" x2="{w}" y2="46" stroke="{MIST}" stroke-opacity="0.14"/>
    {logo_mark_svg(32, 23, 8)}
    <text x="49" y="27" font-family="{mono}" font-size="11" font-weight="600" letter-spacing="1.2" fill="{OFF_WHITE}">CONNECTIONS HUB</text>
    <circle cx="290" cy="23" r="3.5" fill="{EMERALD}"/>
    <text x="299" y="27" font-family="{mono}" font-size="10" font-weight="600" fill="{OFF_WHITE}">OPEN TO WORK</text>

    <text x="20" y="92" font-family="{sans}" font-size="30" font-weight="700" letter-spacing="-0.6" fill="{OFF_WHITE}">Fabio Marinho<tspan fill="{TERRACOTTA_HI}">.</tspan></text>
    <text x="20" y="116" font-family="{sans}" font-size="12.5" font-weight="600" fill="{SAND}">Mid-Level Full-Stack · AI-Assisted Engineering</text>
    <text x="20" y="142" font-family="{sans}" font-size="11.8" fill="{MIST}" fill-opacity="0.9">TypeScript, React, Next.js, Node.js &amp; PostgreSQL</text>
    <text x="20" y="160" font-family="{sans}" font-size="11.5" fill="{SLATE}">São Paulo, BR · Spec-driven production systems</text>
    <line x1="20" y1="182" x2="380" y2="182" stroke="{MIST}" stroke-opacity="0.14"/>

    {"".join(bento_svg)}
    {"".join(metric_svg)}

    <rect x="20" y="542" width="360" height="58" rx="9" fill="{CARD_BG}" fill-opacity="0.8" stroke="{MIST}" stroke-opacity="0.14"/>
    {bar_svg}
    <text x="32" y="588" font-family="{mono}" font-size="9.8" fill="{MIST}">{esc(legend)}</text>

    <text x="20" y="617" font-family="{mono}" font-size="9.5" fill="{SLATE}">connectionshub.com.br</text>
    <text x="380" y="617" text-anchor="end" font-family="{mono}" font-size="9.5" fill="{SLATE}">{data['repos']} public repos · {esc(data['updated'])}</text>
  </g>
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="13.5" fill="none" stroke="{MIST}" stroke-opacity="0.22" stroke-width="1.5"/>
</svg>
'''


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    (ROOT / "assets").mkdir(exist_ok=True)
    stats_path = ROOT / "assets/stats.json"
    data = json.loads(stats_path.read_text(encoding="utf-8")) if args.offline else collect()
    outputs = {
        ROOT / "assets/terminal.svg": render_desktop(data),
        ROOT / "assets/terminal-mobile.svg": render_mobile(data),
        stats_path: json.dumps(data, indent=2) + "\n",
    }
    for path, content in outputs.items():
        path.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
