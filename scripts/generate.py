#!/usr/bin/env python3
"""Generate minimalist editorial GitHub profile header SVGs.
Pure Python standard library — no external fonts, scripts, or foreignObject."""
import argparse
import json
import os
import time
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
USER = "FabioMarinhoDesenvolvedor"

# Official Connections Hub tokens (tokens.css)
BG = "#0D1829"
NAVY = "#183255"
TERRACOTTA = "#C16042"
OFF_WHITE = "#F8F6F0"
MIST = "#CCD6DB"
SLATE = "#8B9CB0"

# Exact official Connections Hub symbol geometry (viewBox 0 0 632.23 632.23)
SYMBOL_PATH = (
    "M395.51,434.35c-29.54,20.64-67.18,30.5-107.2,23.84-59.7-9.92-106.8-56.62-117.15-116.25"
    "-15.79-90.99,53.83-169.96,141.89-169.96,31.88,0,61.35,10.35,85.22,27.88,12.89,9.47,30.73,"
    "8.21,42.04-3.1l.36-.36c13.95-13.95,12.25-37.06-3.63-48.76-31.08-22.91-68.73-37.43-109.6"
    "-40.21-126.89-8.62-232.4,97.56-222.98,224.39,8.03,108.18,98.35,193.46,208.59,193.46,"
    "44.46,0,85.67-13.87,119.56-37.52,18.33-12.79,18.64-39.81.58-52.98h0c-11.18-8.15-26.33"
    "-8.37-37.68-.45Z"
)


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


def render_desktop() -> str:
    w, h = 1040, 204
    sans = "Segoe UI, -apple-system, BlinkMacSystemFont, Inter, Arial, sans-serif"
    mono = "JetBrains Mono, Cascadia Code, Consolas, DejaVu Sans Mono, monospace"

    # Official symbol scaled cleanly to 76x76 on the right (76 / 632.23 = 0.1202)
    sym_x, sym_y, sym_s = 918, 44, 0.1202

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
  <title id="title">Fabio Marinho — Full-Stack Software Engineer</title>
  <desc id="desc">Minimalist editorial header for Fabio Marinho, Full-Stack Software Engineer in São Paulo.</desc>
  <rect width="{w}" height="{h}" rx="12" fill="{BG}"/>

  <!-- Official Connections Hub mark (quiet, top-right) -->
  <g transform="translate({sym_x}, {sym_y}) scale({sym_s})">
    <rect width="632.23" height="632.23" rx="162.68" ry="162.68" fill="{NAVY}"/>
    <circle cx="495.88" cy="364.18" r="32.47" fill="{TERRACOTTA}"/>
    <path d="{SYMBOL_PATH}" fill="{OFF_WHITE}" fill-opacity="0.92"/>
  </g>

  <!-- Editorial Typography -->
  <text x="48" y="54" font-family="{mono}" font-size="11.5" font-weight="500" letter-spacing="2.2" fill="{SLATE}">FULL-STACK SOFTWARE ENGINEER  ·  SÃO PAULO, BR</text>
  <text x="46" y="114" font-family="{sans}" font-size="46" font-weight="700" letter-spacing="-1.2" fill="{OFF_WHITE}">Fabio Marinho<tspan fill="{TERRACOTTA}">.</tspan></text>

  <!-- Single Architectural Hairline -->
  <line x1="48" y1="146" x2="{w - 48}" y2="146" stroke="{MIST}" stroke-opacity="0.16" stroke-width="1"/>

  <!-- Quiet Bottom Metadata Row -->
  <text x="48" y="176" font-family="{sans}" font-size="13.5" font-weight="500" fill="{MIST}" fill-opacity="0.86">TypeScript · React · Next.js · Node.js · PostgreSQL · Rust · AI-Assisted Engineering</text>
  <text x="{w - 48}" y="176" text-anchor="end" font-family="{mono}" font-size="12" fill="{SLATE}">connectionshub.com.br</text>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="11.5" fill="none" stroke="{MIST}" stroke-opacity="0.14"/>
</svg>
'''


def render_mobile() -> str:
    w, h = 400, 196
    sans = "Segoe UI, -apple-system, BlinkMacSystemFont, Inter, Arial, sans-serif"
    mono = "JetBrains Mono, Cascadia Code, Consolas, DejaVu Sans Mono, monospace"

    # Official symbol scaled to 44x44 (44 / 632.23 = 0.0696)
    sym_x, sym_y, sym_s = 332, 24, 0.0696

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title-m desc-m">
  <title id="title-m">Fabio Marinho — Full-Stack Software Engineer</title>
  <desc id="desc-m">Minimalist mobile editorial header for Fabio Marinho.</desc>
  <rect width="{w}" height="{h}" rx="12" fill="{BG}"/>

  <g transform="translate({sym_x}, {sym_y}) scale({sym_s})">
    <rect width="632.23" height="632.23" rx="162.68" ry="162.68" fill="{NAVY}"/>
    <circle cx="495.88" cy="364.18" r="32.47" fill="{TERRACOTTA}"/>
    <path d="{SYMBOL_PATH}" fill="{OFF_WHITE}" fill-opacity="0.92"/>
  </g>

  <text x="24" y="42" font-family="{mono}" font-size="10" font-weight="500" letter-spacing="1.6" fill="{SLATE}">FULL-STACK ENGINEER · SP, BR</text>
  <text x="23" y="92" font-family="{sans}" font-size="34" font-weight="700" letter-spacing="-0.8" fill="{OFF_WHITE}">Fabio Marinho<tspan fill="{TERRACOTTA}">.</tspan></text>

  <line x1="24" y1="118" x2="{w - 24}" y2="118" stroke="{MIST}" stroke-opacity="0.16" stroke-width="1"/>

  <text x="24" y="145" font-family="{sans}" font-size="12" font-weight="500" fill="{MIST}" fill-opacity="0.88">TypeScript · React · Next.js · Node.js · PostgreSQL</text>
  <text x="24" y="171" font-family="{mono}" font-size="11" fill="{SLATE}">connectionshub.com.br</text>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="11.5" fill="none" stroke="{MIST}" stroke-opacity="0.14"/>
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
        ROOT / "assets/terminal.svg": render_desktop(),
        ROOT / "assets/terminal-mobile.svg": render_mobile(),
        stats_path: json.dumps(data, indent=2) + "\n",
    }
    for path, content in outputs.items():
        path.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
