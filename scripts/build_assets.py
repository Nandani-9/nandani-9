#!/usr/bin/env python3
"""
Builds the SVGs used by the profile README (assets/*.svg).

Edit the CONFIG block, then run:   python scripts/build_assets.py
Only the Python standard library is needed.

Section headers and the footer come in two versions (dark/ and light/) so they
read well in both GitHub themes; the README picks the right one automatically.

    python scripts/build_assets.py --banners OUT_DIR
also writes a banner.svg for each project repo into OUT_DIR/<repo>/assets/.
"""

import html
import os
import sys

# ─────────────────────────────── CONFIG ────────────────────────────────
USERNAME = "nandani-9"
NAME = "Nandani Juyal"
SUBTITLE = "Cybersecurity | Systems Programming | Full Stack Development"
PROMPT = "nandani@kernel"
WHOAMI = "nandani juyal  ·  cs student  ·  full stack dev intern"
FOCUS = [
    ("security", "caesar cipher, image encryption, keystroke capture, packet sniffing"),
    ("systems", "a mini OS in C: heap allocator, processes, deadlock detection"),
    ("low_level", "16-bit x86 boot sector written in NASM"),
    ("web", "live campus bus tracker: React + Flask + MongoDB on Leaflet maps"),
]
PROJECTS = "MiniOS/   Smart-Bus-Tracking-System/   PRODIGY_CS_01..05/"
SECTIONS = [  # file name, number, title, right-hand hint
    ("h-about", 1, "ABOUT", "~/whoami"),
    ("h-stack", 2, "TECH STACK", "~/tools"),
    ("h-stats", 3, "TELEMETRY", "~/stats"),
    ("h-snake", 4, "CONTRIBUTIONS", "~/activity"),
]
# ───────────────────────────────────────────────────────────────────────

BANNER = "#5b21b6"      # wave banner
BANNER_2 = "#4c1d95"    # wave shadow
ACCENT = "#a78bfa"      # violet
ACCENT_2 = "#f472b6"    # pink
GREEN = "#34d399"
MONO = "'JetBrains Mono','Fira Code','SFMono-Regular',Consolas,Menlo,monospace"
SANS = "'Segoe UI',Ubuntu,'Helvetica Neue',Helvetica,Arial,sans-serif"

THEMES = {
    "dark": {"title": "#f0ecff", "muted": "#7d8590", "line": "#30363d"},
    "light": {"title": "#1f1530", "muted": "#6e7781", "line": "#d0d7de"},
}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
REDUCED = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } .rv { clip-path: none !important; } }"


def esc(s):
    return html.escape(str(s), quote=True)


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", os.path.relpath(path))


def wave_banner(title, subtitle, height=230, title_size=46, sub_size=19):
    """Solid colour banner with a wavy bottom edge (the 'capsule' look)."""
    W, H = 1000, height
    base = H - 70
    back = (f"M0 {base - 10} C 180 {base + 40}, 360 {base - 30}, 560 {base + 6} "
            f"S 860 {base + 30}, 1000 {base - 14} V 0 H 0 Z")
    front = (f"M0 {base + 6} C 220 {base + 52}, 420 {base - 6}, 640 {base + 20} "
             f"S 900 {base + 44}, 1000 {base + 14} V 0 H 0 Z")
    ty = base * 0.5 + title_size * 0.15
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}: {esc(subtitle)}">
<style>
  .t {{ font: 700 {title_size}px {SANS}; fill: #ffffff; text-anchor: middle; }}
  .s {{ font: 600 {sub_size}px {SANS}; fill: #ffffff; text-anchor: middle; opacity: .92; }}
  .fade {{ opacity: 0; animation: fade 1.2s ease-out .1s forwards; }}
  .fade2 {{ opacity: 0; animation: fade 1.2s ease-out .45s forwards; }}
  @keyframes fade {{ to {{ opacity: 1; }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} .fade, .fade2 {{ opacity: 1; }} }}
</style>
<path d="{back}" fill="{BANNER_2}"/>
<path d="{front}" fill="{BANNER}"/>
<g class="fade"><text x="{W / 2}" y="{ty:.0f}" class="t">{esc(title)}</text></g>
<g class="fade2"><text x="{W / 2}" y="{ty + sub_size + 20:.0f}" class="s">{esc(subtitle)}</text></g>
</svg>
"""


def section_header(num, title, hint, theme):
    c = THEMES[theme]
    W, H = 1000, 70
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{num:02d} // {esc(title)}">
<defs>
  <linearGradient id="g" gradientUnits="userSpaceOnUse" x1="6" y1="0" x2="994" y2="0">
    <stop offset="0" stop-color="{ACCENT_2}"/><stop offset=".25" stop-color="{ACCENT}"/>
    <stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/>
  </linearGradient>
</defs>
<style>
  .n {{ font: 700 14px {MONO}; fill: {ACCENT_2}; letter-spacing: 2px; }}
  .t {{ font: 800 26px {MONO}; fill: {c['title']}; letter-spacing: 4px; }}
  .h {{ font: 500 12px {MONO}; fill: {c['muted']}; letter-spacing: 1px; }}
  .rv {{ clip-path: inset(0 100% 0 0); animation: rv .9s steps({len(title)}) forwards; }}
  .line {{ stroke-dasharray: 1000; stroke-dashoffset: 1000; animation: draw 1.6s cubic-bezier(.6,0,.2,1) .2s forwards; }}
  .run {{ opacity: 0; animation: run 3.5s linear 1.8s infinite; }}
  .node {{ transform-box: fill-box; transform-origin: center; animation: node 2.2s ease-in-out infinite; }}
  @keyframes rv {{ to {{ clip-path: inset(0 0 0 0); }} }}
  @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
  @keyframes run {{ 0% {{ transform: translateX(0); opacity: 0; }} 5%, 95% {{ opacity: 1; }} 100% {{ transform: translateX(640px); opacity: 0; }} }}
  @keyframes node {{ 0%, 100% {{ transform: scale(1); opacity: 1; }} 50% {{ transform: scale(1.7); opacity: .35; }} }}
  {REDUCED}
</style>
<text x="6" y="30" class="n">{num:02d} //</text>
<text x="66" y="31" class="t rv">{esc(title)}</text>
<text x="994" y="30" class="h" text-anchor="end">{esc(hint)}</text>
<line x1="6" y1="52" x2="994" y2="52" stroke="{c['line']}" stroke-width="1"/>
<line x1="6" y1="52" x2="994" y2="52" stroke="url(#g)" stroke-width="2" class="line"/>
<circle cx="6" cy="52" r="4" fill="{ACCENT_2}" class="node"/>
<rect x="6" y="50" width="56" height="4" rx="2" fill="{ACCENT}" class="run"/>
</svg>
"""


def terminal():
    W = 1000
    rows = [("cmd", "whoami"), ("out", WHOAMI), ("gap",), ("cmd", "cat ~/focus.yml")]
    rows += [("kv", k, v) for k, v in FOCUS]
    rows += [("gap",), ("cmd", "ls ~/projects"), ("ok", PROJECTS), ("gap",), ("cursor",)]
    y, t, body = 74, 0.5, []
    for r in rows:
        kind = r[0]
        if kind == "gap":
            y += 13
            continue
        if kind in ("cmd", "cursor"):
            body.append(f'<text x="36" y="{y}" class="ps ln" style="animation-delay:{t:.2f}s">❯</text>')
            if kind == "cmd":
                n = len(r[1])
                body.append(f'<text x="60" y="{y}" class="cmd tp" style="animation-delay:{t + .15:.2f}s;'
                            f'animation-duration:{.035 * n:.2f}s;animation-timing-function:steps({n})">{esc(r[1])}</text>')
                t += .1 + .035 * n + .2
            else:
                body.append(f'<rect x="60" y="{y - 15}" width="10" height="19" fill="{ACCENT}" class="ln blink" style="animation-delay:{t:.2f}s,{t:.2f}s"/>')
        elif kind == "out":
            body.append(f'<text x="60" y="{y}" class="out ln" xml:space="preserve" style="white-space:pre;animation-delay:{t:.2f}s">{esc(r[1])}</text>')
            t += .3
        elif kind == "ok":
            body.append(f'<text x="60" y="{y}" class="ok ln" xml:space="preserve" style="white-space:pre;animation-delay:{t:.2f}s">{esc(r[1])}</text>')
            t += .3
        elif kind == "kv":
            body.append(f'<g class="ln" style="animation-delay:{t:.2f}s"><text x="60" y="{y}" class="k">{esc(r[1])}<tspan class="c">:</tspan></text>'
                        f'<text x="200" y="{y}" class="v">{esc(r[2])}</text></g>')
            t += .22
        y += 26
    H = y + 4
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="whoami: {esc(WHOAMI)}">
<defs>
  <linearGradient id="tb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#110c1d"/><stop offset="1" stop-color="#0a0812"/></linearGradient>
  <linearGradient id="edge" x1="0" x2="1"><stop offset="0" stop-color="{ACCENT_2}"/><stop offset=".5" stop-color="{ACCENT}"/><stop offset="1" stop-color="{ACCENT_2}"/></linearGradient>
</defs>
<style>
  text {{ font: 500 15px {MONO}; }}
  .ps {{ fill: {ACCENT_2}; font-weight: 700; }}
  .cmd {{ fill: #ffffff; font-weight: 600; }}
  .out {{ fill: #d8ccff; }}
  .ok {{ fill: {GREEN}; }}
  .k {{ fill: {ACCENT}; font-weight: 600; }}
  .c {{ fill: #7d8590; }}
  .v {{ fill: #d0cbe0; }}
  .bar {{ font: 600 12px {MONO}; fill: #7d8590; letter-spacing: 1px; }}
  .ln {{ opacity: 0; animation: fade .25s ease-out forwards; }}
  .blink {{ animation-name: fade, blink; animation-duration: .25s, 1s; animation-timing-function: ease-out, steps(1);
            animation-iteration-count: 1, infinite; animation-fill-mode: forwards, none; }}
  .tp {{ clip-path: inset(0 100% 0 0); animation-name: type; animation-fill-mode: forwards; }}
  .edge {{ stroke-dasharray: 240 2600; animation: orbit 8s linear infinite; }}
  @keyframes fade {{ from {{ opacity: 0; transform: translateX(-6px); }} to {{ opacity: 1; transform: none; }} }}
  @keyframes type {{ to {{ clip-path: inset(0 0 0 0); }} }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  @keyframes orbit {{ to {{ stroke-dashoffset: -2840; }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} .ln {{ opacity: 1; }} .tp {{ clip-path: none; }} }}
</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="url(#tb)" stroke="#2a2140"/>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="none" stroke="url(#edge)" stroke-width="2" class="edge" pathLength="2840"/>
<path d="M1 44 H{W - 1}" stroke="#2a2140"/>
<circle cx="28" cy="23" r="6" fill="#ff5f57"/><circle cx="48" cy="23" r="6" fill="#febc2e"/><circle cx="68" cy="23" r="6" fill="#28c840"/>
<text x="{W / 2}" y="27" class="bar" text-anchor="middle">{esc(PROMPT)}: ~ — zsh</text>
{''.join(body)}
</svg>
"""


def footer(theme):
    c = THEMES[theme]
    W, H = 1000, 80
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="End of file">
<defs>
  <linearGradient id="fl" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{W}" y2="0">
    <stop offset="0" stop-color="{ACCENT}" stop-opacity="0"/><stop offset=".5" stop-color="{ACCENT}" stop-opacity=".7"/>
    <stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/>
  </linearGradient>
</defs>
<style>
  .t {{ font: 700 13px {MONO}; fill: {c['title']}; letter-spacing: 3px; }}
  .s {{ font: 500 11px {MONO}; fill: {c['muted']}; letter-spacing: 1px; }}
  .blink {{ animation: blink 1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  {REDUCED}
</style>
<line x1="0" y1="22" x2="{W}" y2="22" stroke="url(#fl)"/>
<text x="{W / 2}" y="50" class="t" text-anchor="middle">[ EOF ]  thanks for stopping by<tspan fill="{ACCENT}" class="blink"> _</tspan></text>
<text x="{W / 2}" y="70" class="s" text-anchor="middle">github.com/{esc(USERNAME)}</text>
</svg>
"""


BANNERS = {
    "MiniOS": "A tiny operating system written in C",
    "Smart-Bus-Tracking-System": "Live campus bus tracking · React + Flask + MongoDB",
    "PRODIGY_CS_01": "Caesar Cipher · Cybersecurity Internship Task 01",
    "PRODIGY_CS_02": "Image Encryption · Cybersecurity Internship Task 02",
    "PRODIGY_CS_03": "Password Complexity Checker · Cybersecurity Internship Task 03",
    "PRODIGY_CS_04": "Keylogger · Cybersecurity Internship Task 04",
    "PRODIGY_CS_05": "Network Packet Analyzer · Cybersecurity Internship Task 05",
}


def main():
    write(os.path.join(ASSETS, "banner.svg"), wave_banner(NAME, SUBTITLE))
    write(os.path.join(ASSETS, "terminal.svg"), terminal())
    for theme in THEMES:
        for fname, num, title, hint in SECTIONS:
            write(os.path.join(ASSETS, theme, f"{fname}.svg"), section_header(num, title, hint, theme))
        write(os.path.join(ASSETS, theme, "footer.svg"), footer(theme))
    if "--banners" in sys.argv:
        out = sys.argv[sys.argv.index("--banners") + 1]
        for repo, sub in BANNERS.items():
            size = 40 if len(repo) < 20 else 36
            write(os.path.join(out, repo, "assets", "banner.svg"),
                  wave_banner(repo, sub, height=200, title_size=size, sub_size=17))


if __name__ == "__main__":
    main()
