#!/usr/bin/env python3
"""
Draws the TELEMETRY cards from live GitHub data:

    assets/generated/stats.svg    GitHub stats
    assets/generated/langs.svg    most used languages
    assets/generated/streak.svg   contributions + streaks

They look like the popular readme-stats cards, but are made inside this repo by
the workflow in .github/workflows/profile.yml every day, so they never break
when a public stats service goes down.

Needs GITHUB_TOKEN (the Action provides it) and GH_LOGIN. Standard library only.

    python scripts/build_stats.py              # live data
    python scripts/build_stats.py --offline    # placeholder cards, no network
"""

import datetime as dt
import html
import json
import math
import os
import sys
import urllib.request

LOGIN = os.environ.get("GH_LOGIN", "nandani-9")
DISPLAY = "Nandani"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
EXCLUDE_REPOS = {LOGIN}          # the profile repo's own scripts don't count
EXCLUDE_LANGS = set()            # e.g. {"CSS", "HTML"}
LANGS_COUNT = 8

BG, BORDER = "#0d0a16", "#241c38"
TITLE, ICON, TEXT, MUTED = "#a78bfa", "#f472b6", "#d0cbe0", "#7d8590"
RING, FIRE, NUM = "#a78bfa", "#f472b6", "#ffffff"
SANS = "'Segoe UI',Ubuntu,'Helvetica Neue',Helvetica,Arial,sans-serif"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "generated")

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, ISSUE, PULL_REQUEST, REPOSITORY]) { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
      nodes {
        name
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } }
      }
    }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
  }
}"""


def esc(s):
    return html.escape(str(s), quote=True)


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json",
                 "User-Agent": f"{LOGIN}-profile-stats"})
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if payload.get("errors"):
        raise SystemExit(f"GitHub API error: {payload['errors']}")
    return payload["data"]["user"]


def streaks(days):
    """days: sorted list of (date, count). Returns (current, longest) as (len, start, end)."""
    best = (0, None, None)
    run, start = 0, None
    for d, c in days:
        if c:
            run, start = (run + 1, start or d)
            if run > best[0]:
                best = (run, start, d)
        else:
            run, start = 0, None
    i = len(days) - 1
    if i >= 0 and days[i][1] == 0:   # no activity yet today: the streak can still be alive
        i -= 1
    end, n = (days[i][0] if i >= 0 else None), 0
    while i >= 0 and days[i][1]:
        n += 1
        i -= 1
    cur = (n, days[i + 1][0] if n else None, end if n else None)
    return cur, best


def summarise(user):
    repos = [r for r in user["repositories"]["nodes"] if r["name"] not in EXCLUDE_REPOS]
    langs = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            name = e["node"]["name"]
            if name in EXCLUDE_LANGS:
                continue
            size, color = langs.get(name, (0, e["node"]["color"] or "#858585"))
            langs[name] = (size + e["size"], color)
    cc = user["contributionsCollection"]
    days = sorted((dt.date.fromisoformat(d["date"]), d["contributionCount"])
                  for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"])
    cur, best = streaks(days)
    return {
        "stars": sum(r["stargazerCount"] for r in repos),
        "commits": cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
        "prs": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"],
        "contributed": user["repositoriesContributedTo"]["totalCount"],
        "total": cc["contributionCalendar"]["totalContributions"],
        "since": days[0][0] if days else None,
        "current": cur, "longest": best,
        "langs": sorted(((n, s, c) for n, (s, c) in langs.items()), key=lambda x: -x[1]),
        "year": dt.date.today().year,
    }


def card(w, h, title=None):
    t = f'<text x="25" y="35" class="title">{esc(title)}</text>' if title else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title or 'GitHub streak')}">
<style>
  .title {{ font: 600 18px {SANS}; fill: {TITLE}; }}
  .stat {{ font: 600 14px {SANS}; fill: {TEXT}; }}
  .bold {{ font-weight: 700; }}
  .lang {{ font: 400 11px {SANS}; fill: {TEXT}; }}
  .big {{ font: 700 28px {SANS}; fill: {NUM}; }}
  .lbl {{ font: 400 14px {SANS}; fill: {TEXT}; }}
  .lblc {{ font: 700 14px {SANS}; fill: {RING}; }}
  .date {{ font: 400 12px {SANS}; fill: {MUTED}; }}
  .row {{ opacity: 0; animation: fade .3s ease-in-out forwards; }}
  .grow {{ transform-box: fill-box; transform-origin: left; transform: scaleX(0); animation: grow 1s ease-in-out forwards; }}
  @keyframes fade {{ to {{ opacity: 1; }} }}
  @keyframes grow {{ to {{ transform: scaleX(1); }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} .row {{ opacity: 1; }} .grow {{ transform: none; }} }}
</style>
<rect x=".5" y=".5" rx="14" width="{w - 1}" height="{h - 1}" fill="{BG}" stroke="{BORDER}"/>
{t}
"""


def icon(kind, x, y):
    """Small 16px glyphs drawn from basic shapes."""
    s = f'fill="none" stroke="{ICON}" stroke-width="1.6"'
    if kind == "star":
        pts = " ".join(f"{x + 8 + (7 if i % 2 == 0 else 3) * math.sin(i * math.pi / 5):.1f},"
                       f"{y + 8.5 - (7 if i % 2 == 0 else 3) * math.cos(i * math.pi / 5):.1f}" for i in range(10))
        return f'<polygon points="{pts}" {s} stroke-linejoin="round"/>'
    if kind == "commit":
        return f'<line x1="{x}" y1="{y + 8}" x2="{x + 16}" y2="{y + 8}" {s}/><circle cx="{x + 8}" cy="{y + 8}" r="3.6" fill="{BG}" stroke="{ICON}" stroke-width="1.6"/>'
    if kind == "pr":
        return (f'<circle cx="{x + 4}" cy="{y + 3}" r="2.2" {s}/><circle cx="{x + 4}" cy="{y + 13}" r="2.2" {s}/>'
                f'<line x1="{x + 4}" y1="{y + 5.2}" x2="{x + 4}" y2="{y + 10.8}" {s}/>'
                f'<circle cx="{x + 12}" cy="{y + 13}" r="2.2" {s}/><path d="M{x + 12} {y + 10.8} V{y + 6} a2 2 0 0 0 -2 -2 H{x + 7}" {s}/>')
    if kind == "issue":
        return f'<circle cx="{x + 8}" cy="{y + 8}" r="6.5" {s}/><circle cx="{x + 8}" cy="{y + 8}" r="1.6" fill="{ICON}"/>'
    return (f'<path d="M{x + 2} {y + 13.5} V{y + 3} a2 2 0 0 1 2 -2 H{x + 14} V{y + 12} H{x + 4} a2 2 0 0 0 0 4 H{x + 14}" {s}/>')


def fmt(v):
    return "—" if v is None else f"{v:,}"


def stats_card(s):
    W, H = 467, 195
    rows = [("star", "Total Stars Earned:", s["stars"]),
            ("commit", f"Total Commits (last year):", s["commits"]),
            ("pr", "Total PRs:", s["prs"]),
            ("issue", "Total Issues:", s["issues"]),
            ("repo", "Contributed to (last year):", s["contributed"])]
    out = [card(W, H, f"{DISPLAY}'s GitHub Stats")]
    for i, (ic, label, val) in enumerate(rows):
        y = 58 + i * 25
        out.append(f'<g class="row" style="animation-delay:{.45 + i * .15:.2f}s">{icon(ic, 25, y)}'
                   f'<text x="50" y="{y + 12.5}" class="stat">{esc(label)}</text>'
                   f'<text x="260" y="{y + 12.5}" class="stat bold">{esc(fmt(val))}</text></g>')
    out.append("</svg>\n")
    return "".join(out)


def langs_card(s):
    W = 467
    langs = s["langs"][:LANGS_COUNT]
    H = 195
    out = [card(W, H, "Most Used Languages")]
    if not langs:
        out.append(f'<text x="25" y="80" class="lang">first sync pending…</text></svg>\n')
        return "".join(out)
    total = sum(v for _, v, _ in langs)
    out.append(f'<clipPath id="bar"><rect x="25" y="55" width="417" height="8" rx="5"/></clipPath>'
               f'<g clip-path="url(#bar)" class="grow">')
    x = 25.0
    for name, v, color in langs:
        w = 417 * v / total
        out.append(f'<rect x="{x:.2f}" y="55" width="{w + .4:.2f}" height="8" fill="{color}"/>')
        x += w
    out.append("</g>")
    for i, (name, v, color) in enumerate(langs):
        col, row = i % 2, i // 2
        lx, ly = 25 + col * 210, 90 + row * 25
        out.append(f'<g class="row" style="animation-delay:{.45 + i * .15:.2f}s"><circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{color}"/>'
                   f'<text x="{lx + 17}" y="{ly}" class="lang">{esc(name)} {100 * v / total:.2f}%</text></g>')
    out.append("</svg>\n")
    return "".join(out)


def d(x):
    return f"{x:%b} {x.day}, {x.year}" if x else ""


def streak_card(s):
    W, H = 760, 195
    cx = [W / 6, W / 2, 5 * W / 6]
    cur_n, cur_a, cur_b = s["current"]
    best_n, best_a, best_b = s["longest"]
    total_range = f"{d(s['since'])} - Present" if s["since"] else ""
    cur_range = (d(cur_a) if cur_a == cur_b else f"{d(cur_a)} - {d(cur_b)}") if cur_n else (d(dt.date.today()) if s["since"] else "")
    best_range = (d(best_a) if best_a == best_b else f"{d(best_a)} - {d(best_b)}") if best_n else ""
    fmtn = (lambda v: "—" if v is None else f"{v:,}")
    return card(W, H) + f"""
<line x1="{W / 3:.0f}" y1="28" x2="{W / 3:.0f}" y2="170" stroke="{BORDER}"/>
<line x1="{2 * W / 3:.0f}" y1="28" x2="{2 * W / 3:.0f}" y2="170" stroke="{BORDER}"/>
<g class="row" style="animation-delay:.6s">
  <text x="{cx[0]:.0f}" y="79" class="big" text-anchor="middle">{esc(fmtn(s['total']))}</text>
  <text x="{cx[0]:.0f}" y="115" class="lbl" text-anchor="middle">Total Contributions</text>
  <text x="{cx[0]:.0f}" y="141" class="date" text-anchor="middle">{esc(total_range)}</text>
</g>
<g class="row" style="animation-delay:.4s">
  <circle cx="{cx[1]:.0f}" cy="71" r="40" fill="none" stroke="{RING}" stroke-width="5"/>
  <rect x="{cx[1] - 13:.0f}" y="19" width="26" height="26" fill="{BG}"/>
  <path d="M{cx[1]:.0f} 20 c6 7 9 12 5 19 c-2 3-6 4-10 3 c-5-2-6-8-3-12 c1 3 3 4 5 4 c-2-5 0-10 3-14 z" fill="{FIRE}"/>
  <text x="{cx[1]:.0f}" y="81" class="big" text-anchor="middle">{esc(fmtn(cur_n if s['since'] else None))}</text>
  <text x="{cx[1]:.0f}" y="140" class="lblc" text-anchor="middle">Current Streak</text>
  <text x="{cx[1]:.0f}" y="164" class="date" text-anchor="middle">{esc(cur_range)}</text>
</g>
<g class="row" style="animation-delay:.8s">
  <text x="{cx[2]:.0f}" y="79" class="big" text-anchor="middle">{esc(fmtn(best_n if s['since'] else None))}</text>
  <text x="{cx[2]:.0f}" y="115" class="lbl" text-anchor="middle">Longest Streak</text>
  <text x="{cx[2]:.0f}" y="141" class="date" text-anchor="middle">{esc(best_range)}</text>
</g>
</svg>
"""


def main():
    if "--offline" in sys.argv or not TOKEN:
        if "--offline" not in sys.argv:
            print("GITHUB_TOKEN not set; writing placeholder cards")
        s = {"stars": None, "commits": None, "prs": None, "issues": None, "contributed": None,
             "total": None, "since": None, "current": (0, None, None), "longest": (0, None, None),
             "langs": [], "year": dt.date.today().year}
    else:
        s = summarise(fetch())
    os.makedirs(OUT, exist_ok=True)
    for name, svg in (("stats.svg", stats_card(s)), ("langs.svg", langs_card(s)), ("streak.svg", streak_card(s))):
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(svg)
        print(f"wrote assets/generated/{name}")


if __name__ == "__main__":
    main()
