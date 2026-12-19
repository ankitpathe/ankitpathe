#!/usr/bin/env python3
"""Generate dark-panel 3D isometric contribution city & fish-tank SVGs for a GitHub profile."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import random
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "profile"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    login
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 5, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
              color
            }
          }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""

MONTH_COLORS = [
    (118, 224, 67),   # neon green
    (181, 228, 56),   # lime
    (245, 208, 51),   # yellow
    (245, 140, 48),   # orange
    (244, 78, 128),   # coral pink
    (222, 62, 188),   # magenta
    (147, 78, 238),   # purple
    (82, 118, 245),   # indigo-blue
    (56, 168, 245),   # sky blue
]


def lerp_color(t: float) -> tuple[int, int, int]:
    """Interpolate smoothly across MONTH_COLORS for t in [0, 1]."""
    t = max(0.0, min(1.0, t))
    scaled = t * (len(MONTH_COLORS) - 1)
    idx = min(int(scaled), len(MONTH_COLORS) - 2)
    frac = scaled - idx
    c1, c2 = MONTH_COLORS[idx], MONTH_COLORS[idx + 1]
    return (
        int(c1[0] + (c2[0] - c1[0]) * frac),
        int(c1[1] + (c2[1] - c1[1]) * frac),
        int(c1[2] + (c2[2] - c1[2]) * frac),
    )


def shade(rgb: tuple[int, int, int], factor: float) -> str:
    r = max(0, min(255, int(rgb[0] * factor)))
    g = max(0, min(255, int(rgb[1] * factor)))
    b = max(0, min(255, int(rgb[2] * factor)))
    return f"rgb({r},{g},{b})"


def fetch_github_data(username: str, token: str) -> dict[str, Any]:
    """Fetch contribution calendar, stats, and language breakdown from GitHub GraphQL API."""
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": username}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "github-profile-alive",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    if "errors" in data:
        raise RuntimeError(f"GitHub GraphQL error: {data['errors']}")
    user = data["data"]["user"]
    if not user:
        raise RuntimeError(f"GitHub user '{username}' not found.")

    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-52:]

    lang_totals: dict[str, dict[str, Any]] = {}
    stars = 0
    for repo in user["repositories"]["nodes"]:
        stars += repo["stargazerCount"]
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            color = edge["node"]["color"] or "#64748b"
            if name not in lang_totals:
                lang_totals[name] = {"size": 0, "color": color}
            lang_totals[name]["size"] += edge["size"]

    sorted_langs = sorted(lang_totals.items(), key=lambda kv: kv[1]["size"], reverse=True)
    total_bytes = sum(v["size"] for _, v in sorted_langs) or 1
    top_langs = [
        {"name": name, "color": info["color"], "pct": round(info["size"] * 100 / total_bytes, 1)}
        for name, info in sorted_langs[:5]
    ]
    if len(sorted_langs) > 5:
        other_pct = round(sum(v["size"] for _, v in sorted_langs[5:]) * 100 / total_bytes, 1)
        if other_pct > 0:
            top_langs.append({"name": "Other", "color": "#475569", "pct": other_pct})

    return {
        "username": user["login"],
        "weeks": weeks,
        "total_contributions": cal["totalContributions"],
        "commits": user["contributionsCollection"]["totalCommitContributions"],
        "prs": user["contributionsCollection"]["totalPullRequestContributions"],
        "repos_owned": user["repositories"]["totalCount"],
        "stars": stars,
        "top_langs": top_langs,
    }


def generate_demo_data(username: str) -> dict[str, Any]:
    """Generate deterministic demo data when no GITHUB_TOKEN is available locally."""
    rng = random.Random(42)
    today = dt.date.today()
    start = today - dt.timedelta(days=52 * 7 - 1)
    weeks = []
    total = 0
    for w in range(52):
        days = []
        for d in range(7):
            cur = start + dt.timedelta(days=w * 7 + d)
            wave = math.sin(w * 0.25) * 3 + 3.5
            count = 0 if rng.random() < 0.35 else max(1, int(rng.expovariate(0.35) + wave * rng.random()))
            if w == 28 and d == 3:
                count = 41
            total += count
            days.append({"date": cur.isoformat(), "contributionCount": count})
        weeks.append({"contributionDays": days})

    return {
        "username": username,
        "weeks": weeks,
        "total_contributions": total,
        "commits": int(total * 0.58),
        "prs": max(12, int(total * 0.09)),
        "repos_owned": 18,
        "stars": 45,
        "top_langs": [
            {"name": "Python", "color": "#3572A5", "pct": 44.0},
            {"name": "TypeScript", "color": "#3178c6", "pct": 28.5},
            {"name": "JavaScript", "color": "#f1e05a", "pct": 14.5},
            {"name": "Shell", "color": "#89e051", "pct": 7.0},
            {"name": "Other", "color": "#475569", "pct": 6.0},
        ],
    }


def compute_streaks(weeks: list[dict[str, Any]]) -> tuple[int, int, tuple[str, int]]:
    days = [d for w in weeks for d in w["contributionDays"]]
    active_days = sum(1 for d in days if d["contributionCount"] > 0)
    best_streak = 0
    cur_streak = 0
    peak_day = ("", 0)
    for d in days:
        c = d["contributionCount"]
        if c > peak_day[1]:
            peak_day = (d["date"], c)
        if c > 0:
            cur_streak += 1
            best_streak = max(best_streak, cur_streak)
        else:
            cur_streak = 0
    return active_days, best_streak, peak_day


def render_city_svg(data: dict[str, Any]) -> str:
    weeks = data["weeks"]
    active_days, best_streak, (peak_date, peak_count) = compute_streaks(weeks)
    total_weeks = len(weeks) or 52

    # Isometric projection parameters
    dx = 6.2
    dy = 3.5
    origin_x = 138.0
    origin_y = 210.0
    max_h = 92.0
    scale_ref = max(peak_count, 10)

    # Build isometric columns back-to-front (week 0..51, day 0..6)
    bars: list[str] = []
    peak_pos = (origin_x, origin_y - 40)

    for w_idx, week in enumerate(weeks):
        t = w_idx / max(1, total_weeks - 1)
        base_rgb = lerp_color(t)
        for d_idx, day in enumerate(week["contributionDays"]):
            cnt = day["contributionCount"]
            cx = origin_x + (w_idx - d_idx) * dx
            cy = origin_y + (w_idx + d_idx) * dy

            if cnt == 0:
                h = 2.0
                top_c = "#172030"
                left_c = "#101722"
                right_c = "#0c111a"
            else:
                h = 6.0 + (math.sqrt(cnt / scale_ref) * max_h)
                top_c = shade(base_rgb, 1.12)
                left_c = shade(base_rgb, 0.85)
                right_c = shade(base_rgb, 0.62)

            # Isometric diamond vertices at top (z = h) and bottom (z = 0)
            p_top = (cx, cy - dy - h)
            p_right = (cx + dx, cy - h)
            p_front = (cx, cy + dy - h)
            p_left = (cx - dx, cy - h)

            b_right = (cx + dx, cy)
            b_front = (cx, cy + dy)
            b_left = (cx - dx, cy)

            if day["date"] == peak_date and cnt > 0:
                peak_pos = p_top

            top_pts = f"{p_top[0]:.1f},{p_top[1]:.1f} {p_right[0]:.1f},{p_right[1]:.1f} {p_front[0]:.1f},{p_front[1]:.1f} {p_left[0]:.1f},{p_left[1]:.1f}"
            left_pts = f"{p_left[0]:.1f},{p_left[1]:.1f} {p_front[0]:.1f},{p_front[1]:.1f} {b_front[0]:.1f},{b_front[1]:.1f} {b_left[0]:.1f},{b_left[1]:.1f}"
            right_pts = f"{p_front[0]:.1f},{p_front[1]:.1f} {p_right[0]:.1f},{p_right[1]:.1f} {b_right[0]:.1f},{b_right[1]:.1f} {b_front[0]:.1f},{b_front[1]:.1f}"

            bars.append(
                f'<polygon points="{left_pts}" fill="{left_c}"/>'
                f'<polygon points="{right_pts}" fill="{right_c}"/>'
                f'<polygon points="{top_pts}" fill="{top_c}"/>'
            )

    # Peak callout
    px, py = peak_pos
    callout_x = min(max(px - 60, 40), 370)
    callout_y = max(py - 46, 78)
    callout = f"""
    <line x1="{px:.1f}" y1="{py:.1f}" x2="{callout_x + 65:.1f}" y2="{callout_y + 30:.1f}" stroke="#fbbf24" stroke-width="1" stroke-dasharray="2,2" opacity="0.8"/>
    <rect x="{callout_x:.1f}" y="{callout_y:.1f}" width="152" height="30" rx="6" fill="#111827" stroke="#374151" stroke-width="1"/>
    <text x="{callout_x + 10:.1f}" y="{callout_y + 12:.1f}" fill="#9ca3af" font-size="8.5" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">peak day · {peak_date}</text>
    <text x="{callout_x + 10:.1f}" y="{callout_y + 24:.1f}" fill="#fde047" font-size="10" font-weight="700" font-family="ui-sans-serif,system-ui,sans-serif">{peak_count} contributions</text>
    """

    # Stat cards (2 columns x 3 rows on right)
    cards_data = [
        ("commits", str(data["commits"]), "#a3e635", "in 52 weeks"),
        ("pull requests", str(data["prs"]), "#facc15", "merged &amp; open"),
        ("repos owned", str(data["repos_owned"]), "#e2e8f0", "public"),
        ("stars", str(data["stars"]), "#fb923c", "across repos"),
        ("active days", str(active_days), "#38bdf8", "of 365 days"),
        ("best streak", f"{best_streak}d", "#c084fc", "consecutive"),
    ]
    stat_cards = []
    for i, (label, val, color, sub) in enumerate(cards_data):
        col = i % 2
        row = i // 2
        x = 570 + col * 130
        y = 32 + row * 72
        stat_cards.append(
            f'<rect x="{x}" y="{y}" width="120" height="62" rx="10" fill="#111827" fill-opacity="0.85" stroke="#1f2937"/>'
            f'<text x="{x + 12}" y="{y + 18}" fill="#94a3b8" font-size="9.5" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">{label}</text>'
            f'<text x="{x + 12}" y="{y + 40}" fill="{color}" font-size="20" font-weight="700" font-family="ui-sans-serif,system-ui,sans-serif">{val}</text>'
            f'<text x="{x + 12}" y="{y + 53}" fill="#64748b" font-size="8.5" font-family="ui-sans-serif,system-ui,sans-serif">{sub}</text>'
        )

    # Top languages donut chart
    donut_cx, donut_cy, donut_r = 612, 316, 32
    circumference = 2 * math.pi * donut_r
    offset = 0.0
    donut_arcs = []
    legend_items = []
    for idx, lang in enumerate(data["top_langs"][:5]):
        seg = circumference * (lang["pct"] / 100.0)
        donut_arcs.append(
            f'<circle cx="{donut_cx}" cy="{donut_cy}" r="{donut_r}" fill="none" stroke="{lang["color"]}" '
            f'stroke-width="10" stroke-dasharray="{seg:.2f} {circumference:.2f}" stroke-dashoffset="{-offset:.2f}" '
            f'transform="rotate(-90 {donut_cx} {donut_cy})"/>'
        )
        offset += seg
        ly = 288 + idx * 16
        legend_items.append(
            f'<circle cx="672" cy="{ly}" r="3.5" fill="{lang["color"]}"/>'
            f'<text x="682" y="{ly + 3}" fill="#cbd5e1" font-size="9.5" font-family="ui-sans-serif,system-ui,sans-serif">{lang["name"]}</text>'
            f'<text x="802" y="{ly + 3}" fill="#64748b" font-size="9.5" text-anchor="end" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">{lang["pct"]}%</text>'
        )

    today_str = dt.date.today().isoformat()
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="420" viewBox="0 0 840 420" role="img" aria-label="3D GitHub contribution city for {data['username']}">
  <defs>
    <radialGradient id="glow1" cx="25%" cy="35%" r="55%">
      <stop offset="0%" stop-color="#22c55e" stop-opacity="0.12"/>
      <stop offset="60%" stop-color="#6366f1" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#0b0f17" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0b101b"/>
      <stop offset="100%" stop-color="#0d1320"/>
    </linearGradient>
  </defs>
  <rect width="840" height="420" rx="16" fill="url(#bgGrad)" stroke="#1e293b" stroke-width="1.2"/>
  <rect width="840" height="420" rx="16" fill="url(#glow1)"/>

  <!-- Header -->
  <text x="28" y="34" fill="#64748b" font-size="11" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">~/year-in-code</text>
  <text x="28" y="68" fill="#f8fafc" font-size="30" font-weight="800" font-family="ui-sans-serif,system-ui,sans-serif">{data['total_contributions']:,}</text>
  <text x="28" y="86" fill="#94a3b8" font-size="11" font-family="ui-sans-serif,system-ui,sans-serif">contributions in the last 12 months · {active_days} active days</text>

  <!-- 3D Isometric City -->
  <g>{"".join(bars)}</g>
  {callout}

  <!-- Right Stat Cards -->
  {"".join(stat_cards)}

  <!-- Top Languages Panel -->
  <rect x="570" y="252" width="250" height="136" rx="10" fill="#111827" fill-opacity="0.85" stroke="#1f2937"/>
  <text x="584" y="272" fill="#e2e8f0" font-size="11" font-weight="600" font-family="ui-sans-serif,system-ui,sans-serif">Top languages</text>
  <text x="804" y="272" fill="#64748b" font-size="9" text-anchor="end" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">by repo bytes</text>
  <circle cx="{donut_cx}" cy="{donut_cy}" r="{donut_r}" fill="none" stroke="#1e293b" stroke-width="10"/>
  {"".join(donut_arcs)}
  <text x="{donut_cx}" y="{donut_cy + 4}" fill="#f8fafc" font-size="11" font-weight="700" text-anchor="middle" font-family="ui-sans-serif,system-ui,sans-serif">{data['repos_owned']}</text>
  <text x="{donut_cx}" y="{donut_cy + 14}" fill="#64748b" font-size="7.5" text-anchor="middle" font-family="ui-sans-serif,system-ui,sans-serif">repos</text>
  {"".join(legend_items)}

  <!-- Footer -->
  <text x="28" y="398" fill="#475569" font-size="9.5" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">@{data['username']} · updated {today_str} · auto-generated via GitHub Actions</text>
</svg>
"""


def render_fish_tank_svg(data: dict[str, Any]) -> str:
    weeks = data["weeks"]
    active_days, _, _ = compute_streaks(weeks)
    total_days = sum(len(w["contributionDays"]) for w in weeks)
    empty_days = total_days - active_days

    cells = []
    start_x, start_y = 28, 46
    step = 15.0
    for w_idx, week in enumerate(weeks):
        for d_idx, day in enumerate(week["contributionDays"]):
            cnt = day["contributionCount"]
            x = start_x + w_idx * step
            y = start_y + d_idx * step
            if cnt == 0:
                fill, opacity = "#111b2a", "0.7"
            elif cnt <= 2:
                fill, opacity = "#166534", "0.95"
            elif cnt <= 5:
                fill, opacity = "#22c55e", "0.95"
            elif cnt <= 10:
                fill, opacity = "#84cc16", "0.95"
            else:
                fill, opacity = "#bef264", "1.0"
            cells.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="11.5" height="11.5" rx="2.5" fill="{fill}" fill-opacity="{opacity}"/>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="190" viewBox="0 0 840 190" role="img" aria-label="Contribution fish tank for {data['username']}">
  <rect width="840" height="190" rx="16" fill="#0b101b" stroke="#1e293b" stroke-width="1.2"/>
  <text x="28" y="28" fill="#64748b" font-size="11" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">~/fish-tank</text>
  <text x="812" y="28" fill="#64748b" font-size="10" text-anchor="end" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">the fish only eats empty days. the commits stay.</text>

  <g>{"".join(cells)}</g>

  <!-- Animated Fish -->
  <g>
    <animateTransform attributeName="transform" type="translate" values="60,95; 720,80; 720,120; 60,115; 60,95" dur="18s" repeatCount="indefinite"/>
    <ellipse cx="0" cy="0" rx="11" ry="6.5" fill="#fb923c"/>
    <polygon points="-10,0 -19,-6 -19,6" fill="#f97316"/>
    <circle cx="5" cy="-1.5" r="1.5" fill="#0f172a"/>
  </g>

  <text x="28" y="172" fill="#64748b" font-size="9.5" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">{active_days} active days · {data['total_contributions']:,} contributions · {empty_days} empty days of fish food</text>
  <text x="812" y="172" fill="#475569" font-size="9.5" text-anchor="end" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">refreshed daily</text>
</svg>
"""


def render_header_svg(username: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="214" viewBox="0 0 840 214" role="img" aria-label="Ankit Pathe - AI/ML Engineer | Generative AI | RAG Pipelines | Python | FastAPI | Full-Stack Development">
  <defs>
    <linearGradient id="hdrBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0b101b"/>
      <stop offset="55%" stop-color="#0f172a"/>
      <stop offset="100%" stop-color="#111827"/>
    </linearGradient>
    <radialGradient id="hdrGlow1" cx="85%" cy="25%" r="45%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#0b101b" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="hdrGlow2" cx="20%" cy="85%" r="45%">
      <stop offset="0%" stop-color="#a855f7" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#0b101b" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="840" height="214" rx="16" fill="url(#hdrBg)" stroke="#1e293b" stroke-width="1.2"/>
  <rect width="840" height="214" rx="16" fill="url(#hdrGlow1)"/>
  <rect width="840" height="214" rx="16" fill="url(#hdrGlow2)"/>

  <!-- Subtle vector/node grid ornament on right -->
  <g opacity="0.24" stroke="#38bdf8" stroke-width="0.9" fill="none">
    <circle cx="728" cy="107" r="64" stroke-dasharray="4 4"/>
    <circle cx="728" cy="107" r="40"/>
    <rect x="706" y="85" width="44" height="44" rx="10" stroke="#a855f7"/>
    <line x1="688" y1="71" x2="710" y2="93" stroke="#22c55e" stroke-opacity="0.7"/>
    <line x1="768" y1="143" x2="746" y2="121" stroke="#38bdf8" stroke-opacity="0.7"/>
  </g>
  <circle cx="688" cy="71" r="3.5" fill="#22c55e" opacity="0.8"/>
  <circle cx="768" cy="143" r="3.5" fill="#38bdf8" opacity="0.8"/>
  <circle cx="728" cy="107" r="15" fill="#0f172a" stroke="#38bdf8" stroke-width="1.5"/>
  <text x="728" y="111" fill="#38bdf8" font-size="11" font-weight="700" text-anchor="middle" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">AI</text>

  <!-- Terminal prompt -->
  <text x="36" y="44" fill="#64748b" font-size="12" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">~ $ whoami --role="ai-ml-engineer"</text>

  <!-- Name & Title -->
  <text x="36" y="92" fill="#f8fafc" font-size="38" font-weight="800" letter-spacing="-0.5" font-family="ui-sans-serif,system-ui,-apple-system,sans-serif">Ankit Pathe</text>
  <text x="36" y="122" fill="#e2e8f0" font-size="15.5" font-weight="600" font-family="ui-sans-serif,system-ui,-apple-system,sans-serif">AI/ML Engineer  |  Generative AI  |  RAG Pipelines</text>
  <text x="36" y="145" fill="#94a3b8" font-size="12.5" font-family="ui-sans-serif,system-ui,-apple-system,sans-serif">Python · FastAPI · Full-Stack Development · Enterprise Applications</text>

  <!-- Pills -->
  <rect x="36" y="164" width="128" height="26" rx="13" fill="#38bdf8" fill-opacity="0.14" stroke="#38bdf8" stroke-opacity="0.45"/>
  <text x="100" y="181" fill="#7dd3fc" font-size="11" font-weight="600" text-anchor="middle" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">@{username}</text>

  <rect x="174" y="164" width="184" height="26" rx="13" fill="#22c55e" fill-opacity="0.12" stroke="#22c55e" stroke-opacity="0.4"/>
  <circle cx="190" cy="177" r="3.5" fill="#4ade80"/>
  <text x="272" y="181" fill="#86efac" font-size="11" font-weight="600" text-anchor="middle" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">ai/ml + full-stack</text>
</svg>
"""


def render_stack_svg() -> str:
    groups = [
        ("AI, ML &amp; RAG", [
            ("Python", "#3776AB"), ("FastAPI", "#009688"), ("Qdrant", "#DC244C"),
            ("LangChain", "#22C55E"), ("scikit-learn", "#F7931E"), ("Pandas", "#818CF8"),
            ("Gemini / OpenAI", "#A855F7"),
        ]),
        ("Full-Stack Engineering", [
            ("React", "#61DAFB"), ("Next.js", "#E2E8F0"), ("TypeScript", "#3178C6"),
            ("JavaScript", "#F7DF1E"), ("Node.js", "#5FA04E"), ("Express", "#94A3B8"),
            ("Prisma", "#CBD5E1"),
        ]),
        ("Data &amp; Workflow", [
            ("SQLite", "#38BDF8"), ("MongoDB", "#47A248"), ("MySQL", "#4479A1"),
            ("Firebase", "#FFCA28"), ("Socket.io", "#E2E8F0"), ("Tailwind", "#06B6D4"),
            ("Pytest", "#0A9EDC"), ("Git", "#F05032"),
        ]),
    ]

    rows_svg: list[str] = []
    y_cursor = 48
    for title, items in groups:
        rows_svg.append(
            f'<text x="28" y="{y_cursor}" fill="#94a3b8" font-size="10.5" font-weight="600" '
            f'font-family="ui-monospace,SFMono-Regular,Menlo,monospace">{title}</text>'
        )
        x_cursor = 28
        pill_y = y_cursor + 10
        for label, color in items:
            w = max(72, len(label) * 7.2 + 28)
            rows_svg.append(
                f'<rect x="{x_cursor:.1f}" y="{pill_y}" width="{w:.1f}" height="28" rx="8" '
                f'fill="#111827" stroke="#1f2937" stroke-width="1"/>'
                f'<circle cx="{x_cursor + 13:.1f}" cy="{pill_y + 14}" r="4" fill="{color}"/>'
                f'<text x="{x_cursor + 24:.1f}" y="{pill_y + 18}" fill="#e2e8f0" font-size="11" '
                f'font-weight="500" font-family="ui-sans-serif,system-ui,sans-serif">{label}</text>'
            )
            x_cursor += w + 8
        y_cursor += 58

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="226" viewBox="0 0 840 226" role="img" aria-label="Full-Stack and Applied AI/ML Technology Stack">
  <rect width="840" height="226" rx="16" fill="#0b101b" stroke="#1e293b" stroke-width="1.2"/>
  <text x="28" y="26" fill="#64748b" font-size="11" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">~/stack</text>
  <text x="812" y="26" fill="#64748b" font-size="10" text-anchor="end" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">verified from repositories · self-hosted SVGs</text>
  {"".join(rows_svg)}
</svg>
"""


def render_contact_svgs() -> dict[str, str]:
    """Generate matching dark-panel SVG contact cards for Email, GitHub, and LinkedIn."""
    email_icon = (
        '<rect x="16" y="13" width="20" height="16" rx="3" fill="none" stroke="#38bdf8" stroke-width="1.6"/>'
        '<path d="M16.8 14.8 L26 21.6 L35.2 14.8" fill="none" stroke="#38bdf8" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    github_icon = (
        '<path transform="translate(16,11) scale(0.84)" fill="#e2e8f0" '
        'd="M12 0C5.37 0 0 5.37 0 12c0 5.31 3.435 9.795 8.205 11.385.6.105.825-.255.825-.57 '
        '0-.285-.015-1.23-.015-2.235-3.015.555-3.795-.735-4.035-1.41-.135-.345-.72-1.41-1.23-1.695-.42-.225-1.02-.78-.015-.795 '
        '.945-.015 1.62.87 1.845 1.23 1.08 1.815 2.805 1.305 3.495.99.105-.78.42-1.305.765-1.605-2.67-.3-5.46-1.335-5.46-5.925 '
        '0-1.305.465-2.385 1.23-3.225-.12-.3-.54-1.53.12-3.18 0 0 1.005-.315 3.3 1.23.96-.27 1.98-.405 3-.405 '
        's2.04.135 3 .405c2.295-1.56 3.3-1.23 3.3-1.23.66 1.65.24 2.88.12 3.18.765.84 1.23 1.905 1.23 3.225 '
        '0 4.605-2.805 5.625-5.475 5.925.435.375.81 1.095.81 2.22 0 1.605-.015 2.895-.015 3.3 0 .315.225.69.825.57 '
        'A12.02 12.02 0 0 0 24 12c0-6.63-5.37-12-12-12z"/>'
    )
    linkedin_icon = (
        '<rect x="16" y="11" width="20" height="20" rx="4" fill="#0a66c2"/>'
        '<path fill="#ffffff" d="M21.2 27.5h-2.4v-8h2.4v8zm-1.2-9.1c-.8 0-1.4-.6-1.4-1.4s.6-1.4 1.4-1.4 1.4.6 1.4 1.4-.6 1.4-1.4 1.4z'
        'm12.8 9.1h-2.4v-4.1c0-1-.4-1.7-1.4-1.7-.7 0-1.2.5-1.4 1-.1.2-.1.4-.1.7v4.1h-2.4s0-6.7 0-8h2.4v1.1'
        'c.3-.5.9-1.3 2.2-1.3 1.6 0 2.9 1.1 2.9 3.4v4.8z"/>'
    )

    specs = [
        ("contact-email.svg", 242, "EMAIL", "ankit.pathe15@gmail.com", "#38bdf8", email_icon, "Email Ankit Pathe"),
        ("contact-github.svg", 190, "GITHUB", "@ankitpathe", "#94a3b8", github_icon, "GitHub Profile"),
        ("contact-linkedin.svg", 214, "LINKEDIN", "in/ankit-pathe-", "#0a66c2", linkedin_icon, "LinkedIn Profile"),
    ]
    out: dict[str, str] = {}
    for fname, width, eyebrow, label, accent, icon_svg, aria in specs:
        out[fname] = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="42" viewBox="0 0 {width} 42" role="img" aria-label="{aria}">
  <rect x="0.6" y="0.6" width="{width - 1.2:.1f}" height="40.8" rx="10" fill="#0d1320" stroke="#1e293b" stroke-width="1.2"/>
  <rect x="8" y="6" width="36" height="30" rx="8" fill="{accent}" fill-opacity="0.12"/>
  {icon_svg}
  <text x="52" y="16.5" fill="#64748b" font-size="8.5" font-weight="600" letter-spacing="0.6" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">{eyebrow}</text>
  <text x="52" y="30" fill="#f1f5f9" font-size="11.5" font-weight="600" font-family="ui-sans-serif,system-ui,-apple-system,sans-serif">{label}</text>
</svg>
"""
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate 3D contribution city and fish tank SVGs.")
    parser.add_argument("--username", default=os.getenv("GITHUB_REPOSITORY_OWNER", "ankitpathe"))
    parser.add_argument("--demo", action="store_true", help="Force demo data without calling GitHub API")
    args = parser.parse_args()

    token = os.getenv("GITHUB_TOKEN") or os.getenv("GH_TOKEN")
    if args.demo or not token:
        print(f"Generating demo SVGs for '{args.username}' (no GITHUB_TOKEN provided)...")
        data = generate_demo_data(args.username)
    else:
        print(f"Fetching live GitHub contributions for '{args.username}'...")
        try:
            data = fetch_github_data(args.username, token)
        except (urllib.error.URLError, RuntimeError) as exc:
            print(f"Warning: API fetch failed ({exc}); falling back to demo data.")
            data = generate_demo_data(args.username)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "header.svg").write_text(render_header_svg(data["username"]), encoding="utf-8")
    (OUT_DIR / "stack.svg").write_text(render_stack_svg(), encoding="utf-8")
    for fname, svg_text in render_contact_svgs().items():
        (OUT_DIR / fname).write_text(svg_text, encoding="utf-8")
    (OUT_DIR / "year-in-code.svg").write_text(render_city_svg(data), encoding="utf-8")
    (OUT_DIR / "fish-tank.svg").write_text(render_fish_tank_svg(data), encoding="utf-8")
    print(f"Generated SVGs in {OUT_DIR}")


if __name__ == "__main__":
    main()
