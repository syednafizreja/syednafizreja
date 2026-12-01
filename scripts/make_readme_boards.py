#!/usr/bin/env python3
"""Draw the profile boards: assets/hero.svg, work.svg, open.svg, tools.svg.

GitHub shows each file through an img tag, so motion is CSS and SMIL inside
the SVG. The static drawing is the figure. Animation only brings the active
study forward, and it stops under prefers-reduced-motion.

Numbers are the ones already printed on the profile. Nothing new is claimed.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"

PAPER = "#07090f"
PANEL = "#0c121b"
LINE = "#243246"
INK = "#f4f1ea"
MUTED = "#93a0b0"
DIM = "#66778a"
STEEL = "#7f93a3"
HOT = "#9fd8dc"
HOT_SOFT = "#d8f7f6"
SAND = "#d2c0a0"
SANS = '"Segoe UI", Helvetica, Arial, sans-serif'
SERIF = 'Georgia, Palatino, "Times New Roman", serif'
MONO = '"Segoe UI Mono", ui-monospace, Consolas, monospace'
CYCLE = "16s"

# Strings the boards must keep. A missing one fails the build.
LOCKED = (
    "0.0659%",
    "0.0175%",
    "1.79%",
    "3.40%",
    "620.9",
    "31.10%",
    "16.05%",
    "25.74%",
    "15.03%",
    "5.7%",
    "32 of 33",
    "5,184",
    "79",
    "84",
    "1e-13",
    "1D, isothermal",
    "elastic only",
)


def poly(pts: list[tuple[float, float]]) -> str:
    return "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def shell_mesh(
    x0: float, x1: float, spring: float, rise: float
) -> tuple[list[str], str, list[tuple[float, float]]]:
    """Vault sprung clear of the beam. Lines, crown, nodes."""
    nu, nv = 11, 5
    rows: list[list[tuple[float, float]]] = []
    for j in range(nv):
        v = j / (nv - 1)
        inset = (1 - v) * 14
        lift = (1 - v) * 16
        row = []
        for i in range(nu):
            u = i / (nu - 1)
            span = 1 - (2 * u - 1) ** 2
            x = x0 + inset + (x1 - x0 - 2 * inset) * u
            y = spring - lift - rise * span
            row.append((x, y))
        rows.append(row)
    lines = [poly(row) for row in rows]
    lines += [poly([rows[j][i] for j in range(nv)]) for i in range(nu)]
    crown = poly(rows[nv // 2])
    nodes = [point for row in rows for point in row]
    return lines, crown, nodes


# Closed NiTi flag, normalised. Two plateaus, a steep load, a steep unload.
FLAG = (
    (0.00, 0.78),
    (0.28, 0.86),
    (0.40, 0.12),
    (0.98, 0.00),
    (0.98, 0.34),
    (0.62, 0.46),
    (0.50, 0.96),
)


def flag(x: float, y: float, w: float, h: float) -> tuple[str, tuple[float, float]]:
    pts = [(x + px * w, y + py * h) for px, py in FLAG]
    return poly(pts) + " Z", pts[0]


def phase_css() -> str:
    return f'''
    .phase {{ opacity: 0.28; }}
    .p0 {{ animation: ph0 {CYCLE} linear infinite; }}
    .p1 {{ animation: ph1 {CYCLE} linear infinite; }}
    .p2 {{ animation: ph2 {CYCLE} linear infinite; }}
    .p3 {{ animation: ph3 {CYCLE} linear infinite; }}
    @keyframes ph0 {{
      0%, 20% {{ opacity: 1; }}
      26%, 95% {{ opacity: 0.28; }}
      100% {{ opacity: 1; }}
    }}
    @keyframes ph1 {{
      0%, 20% {{ opacity: 0.28; }}
      26%, 45% {{ opacity: 1; }}
      51%, 100% {{ opacity: 0.28; }}
    }}
    @keyframes ph2 {{
      0%, 45% {{ opacity: 0.28; }}
      51%, 70% {{ opacity: 1; }}
      76%, 100% {{ opacity: 0.28; }}
    }}
    @keyframes ph3 {{
      0%, 70% {{ opacity: 0.28; }}
      76%, 95% {{ opacity: 1; }}
      100% {{ opacity: 0.28; }}
    }}'''


def motion_off(extra: str) -> str:
    return f'''
    @media (prefers-reduced-motion: reduce) {{
      .glint, .ridge, .node, .phase, .live, .trace, .trace2, .pip, .cell, .grow-up, .grow-down, .scan, .sheen, .orbit {{
        animation: none;
      }}
      .phase {{ opacity: 1; }}
      .mover {{ display: none; }}
      {extra}
    }}'''


def hero() -> str:
    left, mid, right = 640.0, 836.0, 1052.0
    beam, base = 172.0, 268.0
    waist = (beam + base) / 2
    mesh, crown, nodes = shell_mesh(mid + 16, right - 8, beam - 10, 56)
    flag_d, _origin = flag(636, 300, 250, 100)
    braces = [
        poly([(left, waist), (mid, beam)]),
        poly([(left, beam), (mid, waist)]),
        poly([(left, base), (mid, waist)]),
        poly([(left, waist), (mid, base)]),
    ]
    frame = [
        poly([(left, base), (left, beam)]),
        poly([(mid, base), (mid, beam)]),
        poly([(right, base), (right, beam)]),
        poly([(left, beam), (right, beam)]),
        poly([(left - 26, base), (right + 28, base)]),
    ]
    pins = []
    for x in (left, mid, right):
        pins.append(
            f'<path d="M {x - 8:.0f} {base + 11:.0f} H {x + 8:.0f} L {x:.0f} {base:.0f} Z" class="pin"/>'
        )
    mesh_draw = "\n      ".join(f'<path d="{d}" class="steel"/>' for d in mesh)
    nodes_draw = "\n      ".join(
        f'<circle class="node" cx="{x:.1f}" cy="{y:.1f}" r="2.1" style="animation-delay:{-i * 0.045:.2f}s"/>'
        for i, (x, y) in enumerate(nodes)
    )
    brace_draw = "\n      ".join(f'<path d="{d}" class="steel brace"/>' for d in braces)
    brace_hot = "\n      ".join(
        f'<path d="{d}" class="glint" style="animation-delay:{i * 0.45:.2f}s"/>' for i, d in enumerate(braces)
    )
    frame_draw = "\n      ".join(f'<path d="{d}" class="member"/>' for d in frame)

    tabs = [(620, "Alloy"), (760, "Surface"), (910, "Frame"), (1050, "Form")]
    tab_draw = "\n      ".join(
        f'<g class="phase p{i}"><text class="tab" x="{x}" y="458">{name}</text></g>'
        for i, (x, name) in enumerate(tabs)
    )
    lines = [
        "0.0659% to 0.0175% residual",
        "Ribs \u221231.10% at equal volume",
        "Median carbon \u22125.7%",
        "79 of 84 pairs within 5%",
    ]
    line_draw = "\n      ".join(
        f'<text class="result phase p{i}" x="48" y="{348 + 28 * i}">{text}</text>' for i, text in enumerate(lines)
    )
    pills = "\n      ".join(
        f'<g class="phase p{i}">'
        f'<rect x="{48 + i * 122}" y="268" width="112" height="34" rx="17" class="pill"/>'
        f'<text class="pilltext" x="{104 + i * 122}" y="290">0{i + 1}  {label}</text>'
        f"</g>"
        for i, label in enumerate(("Alloy", "Surface", "Frame", "Form"))
    )
    # Playhead holds on each pill, then steps. Times match the phase keyframes.
    playhead = (
        '<circle class="mover" r="3.2" cy="260" fill="#9fd8dc">'
        '<animate attributeName="cx" dur="16s" repeatCount="indefinite" '
        'values="104;104;226;226;348;348;470;470;104" '
        'keyTimes="0;0.20;0.26;0.45;0.51;0.70;0.76;0.95;1"/>'
        "</circle>"
    )
    underline = (
        '<path class="mover" stroke="#9fd8dc" stroke-width="1.6" stroke-linecap="round" fill="none" d="M620 470 H676">'
        '<animate attributeName="d" dur="16s" repeatCount="indefinite" '
        'values="M620 470 H676;M620 470 H676;M760 470 H836;M760 470 H836;'
        'M910 470 H970;M910 470 H970;M1050 470 H1102;M1050 470 H1102;M620 470 H676" '
        'keyTimes="0;0.20;0.26;0.45;0.51;0.70;0.76;0.95;1"/>'
        "</path>"
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1200 520" role="img" aria-labelledby="title desc">
  <title id="title">Syed Nafiz Reja Hasib. Mechanics, verification, and low-carbon design.</title>
  <desc id="desc">A two-bay frame. The left bay is a NiTi diagrid with a flag loop. The right bay carries a shell vault. Four studies take turns: residual drift 0.0659 percent to 0.0175 percent, ribs minus 31.10 percent, median carbon minus 5.7 percent, and 79 of 84 pairs within 5 percent.</desc>
  <defs>
    <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M24 0 H0 V24" fill="none" stroke="#121a26" stroke-width="1"/>
    </pattern>
    <radialGradient id="lamp" cx="72%" cy="18%" r="48%">
      <stop offset="0" stop-color="{HOT}" stop-opacity="0.20"/>
      <stop offset="0.55" stop-color="{HOT}" stop-opacity="0.05"/>
      <stop offset="1" stop-color="{HOT}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{HOT}" stop-opacity="0"/>
      <stop offset="0.5" stop-color="{HOT_SOFT}" stop-opacity="0.16"/>
      <stop offset="1" stop-color="{HOT}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="board"><rect width="1200" height="520" rx="22"/></clipPath>
    <clipPath id="stage"><rect x="568" y="24" width="608" height="472" rx="16"/></clipPath>
  </defs>
  <style>
    .eye {{ fill: {HOT}; font-family: {MONO}; font-size: 12px; letter-spacing: 2.6px; }}
    .name {{ fill: {INK}; font-family: {SERIF}; font-size: 34px; }}
    .head {{ fill: {INK}; font-family: {SANS}; font-size: 18px; font-weight: 600; }}
    .sub {{ fill: {MUTED}; font-family: {SANS}; font-size: 14px; }}
    .result {{ fill: {MUTED}; font-family: {SANS}; font-size: 15px; }}
    .pill {{ fill: #101820; stroke: {LINE}; }}
    .pilltext {{ fill: {INK}; font-family: {MONO}; font-size: 12px; letter-spacing: 0.8px; text-anchor: middle; }}
    .steel {{ fill: none; stroke: {STEEL}; stroke-width: 1.15; stroke-linejoin: round; }}
    .brace {{ stroke-width: 1.45; }}
    .member {{ fill: none; stroke: #c5d0d8; stroke-width: 2.2; stroke-linejoin: round; stroke-linecap: square; }}
    .pin {{ fill: #101820; stroke: {STEEL}; stroke-width: 1; }}
    .joint {{ fill: {HOT_SOFT}; }}
    .glint {{ fill: none; stroke: {HOT_SOFT}; stroke-width: 1.8; stroke-linecap: round; stroke-dasharray: 22 180; animation: glide 4.8s linear infinite; }}
    .ridge {{ fill: none; stroke: {HOT}; stroke-width: 1.7; stroke-linecap: round; stroke-dasharray: 18 240; animation: glide 4.2s linear infinite; }}
    .node {{ fill: {HOT}; opacity: 0.35; animation: ripple 2.8s ease-in-out infinite; }}
    .flag {{ fill: none; stroke: {HOT}; stroke-width: 1.7; stroke-linejoin: round; stroke-linecap: round; }}
    .bead {{ fill: {HOT_SOFT}; }}
    .halo {{ fill: {HOT}; opacity: 0.28; }}
    .tab {{ fill: {INK}; font-family: {MONO}; font-size: 12px; letter-spacing: 1.6px; }}
    .tiny {{ fill: {DIM}; font-family: {MONO}; font-size: 10px; }}
    .tick {{ fill: none; stroke: #314458; stroke-width: 1; }}
    .live {{ fill: {HOT}; animation: blink 2.6s ease-in-out infinite; }}
    .scan {{ fill: {HOT_SOFT}; opacity: 0.22; }}
    .orbit {{ fill: none; stroke: {HOT}; stroke-width: 1; stroke-dasharray: 10 46; animation: spin 18s linear infinite; transform-origin: 1096px 64px; }}
    @keyframes glide {{ to {{ stroke-dashoffset: -202; }} }}
    @keyframes ripple {{
      0%, 100% {{ opacity: 0.2; }}
      18% {{ opacity: 1; }}
    }}
    @keyframes blink {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.2; }}
    }}
    @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
    {phase_css()}
    {motion_off("")}
  </style>
  <g clip-path="url(#board)">
    <rect width="1200" height="520" fill="{PAPER}"/>
    <rect width="1200" height="520" fill="url(#grid)"/>
    <path class="tick" d="M28 28 H72 M28 28 V72 M1172 28 H1128 M1172 28 V72 M28 492 H72 M28 492 V448 M1172 492 H1128 M1172 492 V448"/>
    <circle class="live" cx="48" cy="68" r="3.4"/>
    <text class="eye" x="62" y="72">COMPUTATIONAL MECHANICS</text>
    <text class="name" x="48" y="124">Syed Nafiz Reja Hasib</text>
    <text class="head" x="48" y="172">Mechanics, verification, and</text>
    <text class="head" x="48" y="198">low-carbon design in one workflow.</text>
    <text class="sub" x="48" y="234">Shells, superelastic NiTi, seismic carbon.</text>
    {playhead}
    {pills}
    {line_draw}
    <g clip-path="url(#stage)">
      <rect x="568" y="24" width="608" height="472" fill="{PANEL}"/>
      <rect x="568" y="24" width="608" height="472" fill="url(#lamp)"/>
      <rect class="sheen mover" x="568" y="24" width="140" height="472" fill="url(#sheen)">
        <animate attributeName="x" values="480;1180" dur="7.5s" repeatCount="indefinite"/>
      </rect>
      <rect class="scan mover" x="568" y="40" width="608" height="1.5">
        <animate attributeName="y" values="36;480;36" dur="8s" repeatCount="indefinite"/>
      </rect>
      <text class="eye" x="592" y="56">VIEW</text>
      <circle class="orbit" cx="1096" cy="64" r="16"/>
      <circle cx="1096" cy="64" r="2" fill="{HOT}"/>
      <path d="M592 72 H1128" stroke="{LINE}" stroke-width="1"/>
      {frame_draw}
      {"".join(pins)}
      <g class="phase p2">
        {frame_draw.replace('class="member"', 'class="ridge"')}
      </g>
      {brace_draw}
      <g class="phase p0">
        {brace_hot}
      </g>
      {mesh_draw}
      <g class="phase p1">
        <path d="{crown}" class="ridge"/>
        {mesh_draw.replace('class="steel"', 'class="glint"')}
      </g>
      <g class="phase p3">
        {nodes_draw}
      </g>
      <circle class="joint" cx="{left:.0f}" cy="{beam:.0f}" r="2.6"/>
      <circle class="joint" cx="{mid:.0f}" cy="{beam:.0f}" r="2.6"/>
      <circle class="joint" cx="{right:.0f}" cy="{beam:.0f}" r="2.6"/>
      <text class="tab" x="592" y="296">NiTi</text>
      <path d="M636 404 H900" class="tick"/>
      <path d="M636 300 V404" class="tick"/>
      <text class="tiny" x="820" y="390">strain</text>
      <path id="flag" class="flag" d="{flag_d}"/>
      <path d="{flag_d}" class="glint"/>
      <circle class="halo mover" r="8">
        <animateMotion dur="9s" repeatCount="indefinite" rotate="0">
          <mpath href="#flag" xlink:href="#flag"/>
        </animateMotion>
      </circle>
      <circle class="bead" r="3.2">
        <animateMotion dur="9s" repeatCount="indefinite">
          <mpath href="#flag" xlink:href="#flag"/>
        </animateMotion>
      </circle>
      <circle class="bead mover" r="2.1" opacity="0.7">
        <animateMotion dur="9s" begin="1.6s" repeatCount="indefinite">
          <mpath href="#flag" xlink:href="#flag"/>
        </animateMotion>
      </circle>
      <path d="M592 430 H1128" stroke="{LINE}" stroke-width="1"/>
      {tab_draw}
      {underline}
    </g>
  </g>
  <rect x="568.5" y="24.5" width="607" height="471" rx="16" fill="none" stroke="{LINE}"/>
  <rect x="0.5" y="0.5" width="1199" height="519" rx="22" fill="none" stroke="{LINE}"/>
</svg>
'''


def bars() -> str:
    """Equal-volume buckling change. Order is the study order, not the ranking."""
    specs = [
        ("ribs", -31.10, SAND, "grow-down"),
        ("grid", 16.05, HOT, "grow-up"),
        ("thick", 25.74, HOT, "grow-up"),
        ("dent", 15.03, STEEL, "grow-up"),
    ]
    zero = 108
    scale = 46 / 25.74
    parts = [
        f'<path d="M20 {zero} H250" stroke="{LINE}" stroke-width="1"/>',
        f'<text class="tiny" x="16" y="{zero + 4}">0</text>',
    ]
    for i, (label, value, color, grow) in enumerate(specs):
        height = abs(value) * scale
        x = 36 + i * 58
        y = zero if value < 0 else zero - height
        sign = "\u2212" if value < 0 else "+"
        delay = f' style="animation-delay:{i * 0.18:.2f}s"'
        parts.append(
            f'<rect class="{grow}"{delay} x="{x}" y="{y:.1f}" width="30" height="{height:.1f}" rx="2" fill="{color}"/>'
        )
        parts.append(
            f'<text class="tiny" x="{x + 15}" y="162" text-anchor="middle">{sign}{abs(value):.2f}</text>'
        )
        parts.append(f'<text class="tiny" x="{x + 15}" y="176" text-anchor="middle">{label}</text>')
    return "\n      ".join(parts)


def pips() -> str:
    parts = []
    for i in range(33):
        col, row = i % 11, i // 11
        x, y = 18 + col * 23, 78 + row * 26
        delay = "" if i == 32 else f' style="animation-delay:{i * 0.07:.2f}s"'
        klass = "pip last" if i == 32 else "pip"
        color = SAND if i == 32 else HOT
        parts.append(f'<rect class="{klass}"{delay} x="{x}" y="{y}" width="15" height="15" rx="3" fill="{color}"/>')
    return "\n      ".join(parts)


def cells() -> str:
    parts = [
        '<rect class="scan mover" x="16" y="64" width="248" height="12" fill="#9fd8dc" opacity="0.10">'
        '<animate attributeName="y" values="64;64;166;166" keyTimes="0;0.08;0.9;1" dur="4.6s" repeatCount="indefinite"/>'
        "</rect>"
    ]
    for i in range(84):
        col, row = i % 12, i // 12
        x, y = 16 + col * 21, 66 + row * 16
        dim = i >= 79
        delay = "" if dim else f' style="animation-delay:{i * 0.035:.2f}s"'
        klass = "cell dim" if dim else "cell"
        color = SAND if dim else HOT
        parts.append(f'<rect class="{klass}"{delay} x="{x}" y="{y}" width="16" height="11" rx="1.5" fill="{color}"/>')
    return "\n      ".join(parts)


def flag_card() -> str:
    d, _origin = flag(22, 62, 236, 86)
    return f'''<path id="cardflag" class="flag" d="{d}"/>
      <path d="{d}" class="glint"/>
      <circle class="halo mover" r="7">
        <animateMotion dur="7s" repeatCount="indefinite">
          <mpath href="#cardflag" xlink:href="#cardflag"/>
        </animateMotion>
      </circle>
      <circle class="bead" r="3.1">
        <animateMotion dur="7s" repeatCount="indefinite">
          <mpath href="#cardflag" xlink:href="#cardflag"/>
        </animateMotion>
      </circle>
      <circle class="bead mover" r="2" opacity="0.75">
        <animateMotion dur="7s" begin="1.3s" repeatCount="indefinite">
          <mpath href="#cardflag" xlink:href="#cardflag"/>
        </animateMotion>
      </circle>'''


def reticle(x: float, y: float, dur: str) -> str:
    return (
        f'<g>'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {x:.0f} {y:.0f}" to="360 {x:.0f} {y:.0f}" dur="{dur}" repeatCount="indefinite"/>'
        f'<circle cx="{x:.0f}" cy="{y:.0f}" r="8" fill="none" stroke="{HOT}" stroke-width="1" opacity="0.85"/>'
        f'<path d="M{x:.0f} {y - 11:.0f} V{y + 11:.0f} M{x - 11:.0f} {y:.0f} H{x + 11:.0f}" '
        f'stroke="{HOT}" stroke-width="0.7" fill="none" opacity="0.85"/>'
        f"</g>"
    )


def card(i: int, title: str, stat: str, lines: list[tuple[str, str]], diagram: str) -> str:
    x = 16 + i * 294
    body = "\n      ".join(
        f'<text class="{kind}" x="20" y="{236 + 22 * k}">{text}</text>' for k, (kind, text) in enumerate(lines)
    )
    return f'''<g transform="translate({x} 16)">
      <rect width="280" height="392" rx="18" fill="{PANEL}" stroke="{LINE}"/>
      <rect class="trace" width="280" height="392" rx="18" pathLength="100"/>
      <rect class="trace2" width="280" height="392" rx="18" pathLength="100"/>
      <text class="idx" x="20" y="38">0{i + 1}</text>
      <text class="title" x="52" y="38">{title}</text>
      {reticle(248, 30, f"{14 + i * 2}s")}
      <path d="M20 54 H260" stroke="{LINE}"/>
      {diagram}
      <text class="stat" x="20" y="214">{stat}</text>
      {body}
    </g>'''


def work() -> str:
    cards = [
        card(
            0,
            "Alloy",
            "0.0659% to 0.0175%",
            [("body", "residual drift"), ("body", "Peak 1.79% to 3.40%"), ("body", "+620.9 kgCO2e"), ("limit", "1D, isothermal")],
            flag_card(),
        ),
        card(
            1,
            "Surface",
            "\u221231.10% ribs",
            [("body", "+16.05% grid"), ("body", "+25.74% thickness"), ("body", "+15.03% with a dent"), ("limit", "elastic only")],
            bars(),
        ),
        card(
            2,
            "Frame",
            "\u22125.7% median",
            [("body", "whole-building A1-A3"), ("body", "32 of 33 frames"), ("body", "5,184 designs"), ("limit", "frame dilutes the floor")],
            pips(),
        ),
        card(
            3,
            "Form",
            "79 / 84 within 5%",
            [("body", "seismic pairs"), ("body", "ShellForm, ShellLab"), ("body", "equilibrium to 1e-13 m"), ("limit", "buckling governs")],
            cells(),
        ),
    ]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1200 424" role="img" aria-labelledby="st sd">
  <title id="st">Four studies: alloy, surface, frame, form.</title>
  <desc id="sd">Residual drift 0.0659 percent to 0.0175 percent. Ribs minus 31.10 percent, orthogonal grid plus 16.05 percent, thickness plus 25.74 percent and plus 15.03 percent with a dent. Median carbon minus 5.7 percent on 32 of 33 frames. 79 of 84 pairs within 5 percent.</desc>
  <style>
    .idx {{ fill: {HOT}; font-family: {MONO}; font-size: 12px; letter-spacing: 1px; }}
    .title {{ fill: {INK}; font-family: {SERIF}; font-size: 20px; }}
    .stat {{ fill: {INK}; font-family: {SERIF}; font-size: 20px; }}
    .body {{ fill: {MUTED}; font-family: {SANS}; font-size: 14px; }}
    .limit {{ fill: {SAND}; font-family: {SANS}; font-size: 14px; }}
    .tiny {{ fill: {MUTED}; font-family: {MONO}; font-size: 10px; }}
    .flag {{ fill: none; stroke: {HOT}; stroke-width: 1.7; stroke-linejoin: round; stroke-linecap: round; }}
    .glint {{ fill: none; stroke: {HOT_SOFT}; stroke-width: 1.7; stroke-linecap: round; stroke-dasharray: 24 190; animation: glide 5s linear infinite; }}
    .bead {{ fill: {HOT_SOFT}; }}
    .halo {{ fill: {HOT}; opacity: 0.30; }}
    .trace {{ fill: none; stroke: {HOT}; stroke-width: 1.3; stroke-dasharray: 12 88; animation: march 8s linear infinite; }}
    .trace2 {{ fill: none; stroke: {HOT}; stroke-width: 1; stroke-dasharray: 4 96; opacity: 0.7; animation: march 8s linear infinite reverse; }}
    .pip {{ animation: comet 2.6s ease-in-out infinite; }}
    .pip.last {{ animation: none; }}
    .cell {{ animation: comet 3.4s ease-in-out infinite; }}
    .cell.dim {{ animation: none; opacity: 0.95; }}
    .grow-up, .grow-down {{ animation: glow 3.2s ease-in-out infinite; }}
    .orbit {{ animation: spin 16s linear infinite; }}
    @keyframes glide {{ to {{ stroke-dashoffset: -214; }} }}
    @keyframes march {{ to {{ stroke-dashoffset: -100; }} }}
    @keyframes comet {{
      0%, 100% {{ opacity: 0.38; }}
      10%, 18% {{ opacity: 1; }}
    }}
    @keyframes glow {{
      0%, 100% {{ opacity: 0.8; }}
      35%, 55% {{ opacity: 1; }}
    }}
    @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
    {motion_off(".pip, .cell { opacity: 1; }")}
  </style>
  <rect width="1200" height="424" rx="22" fill="{PAPER}"/>
  {"".join(cards)}
  <rect x="0.5" y="0.5" width="1199" height="423" rx="22" fill="none" stroke="{LINE}"/>
</svg>
'''


def open_board() -> str:
    """Three limits. Wording stays inside the README sentences."""
    gap_flag, _origin = flag(78, 46, 220, 58)
    gap_flag = gap_flag[:-2]
    arch = poly([(110, 108), (150, 70), (190, 60), (230, 70), (270, 108)])
    dent = poly([(110, 108), (150, 70), (172, 82), (196, 52), (230, 70), (270, 108)])
    pips = []
    for i in range(33):
        col, row = i % 11, i // 11
        x, y = 20 + col * 22, 50 + row * 18
        if i == 32:
            pips.append(f'<rect class="pip last" x="{x}" y="{y}" width="14" height="14" rx="2" fill="{SAND}"/>')
        else:
            pips.append(
                f'<rect class="pip" style="animation-delay:{i * 0.06:.2f}s" x="{x}" y="{y}" width="14" height="14" rx="2" fill="{HOT}"/>'
            )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1200 250" role="img" aria-labelledby="ot od">
  <title id="ot">Three limits still open.</title>
  <desc id="od">A return map with temperature, a third dimension, and fatigue. A mode-1 dent cuts the thickness gain from 25.74 percent to 15.03 percent, and the comparison is still elastic. The median whole-building drop is 5.7 percent on 32 of 33 frames. The NiTi devices cost 620.9 kgCO2e.</desc>
  <style>
    .kicker {{ fill: {HOT}; font-family: {MONO}; font-size: 11px; letter-spacing: 2px; }}
    .title {{ fill: {INK}; font-family: {SERIF}; font-size: 20px; }}
    .body {{ fill: {MUTED}; font-family: {SANS}; font-size: 14px; }}
    .limit {{ fill: {SAND}; font-family: {SANS}; font-size: 14px; }}
    .flag {{ fill: none; stroke: {HOT}; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round; }}
    .glint {{ fill: none; stroke: {HOT_SOFT}; stroke-width: 1.5; stroke-linecap: round; stroke-dasharray: 16 120; animation: glide 4.4s linear infinite; }}
    .bead {{ fill: {HOT_SOFT}; }}
    .steel {{ fill: none; stroke: {STEEL}; stroke-width: 1.4; stroke-linejoin: round; }}
    .dent {{ fill: none; stroke: {SAND}; stroke-width: 1.8; stroke-linejoin: round; }}
    .pip {{ animation: comet 2.8s ease-in-out infinite; }}
    .pip.last {{ animation: none; }}
    .trace {{ fill: none; stroke: {HOT}; stroke-width: 1.2; stroke-dasharray: 10 90; animation: march 9s linear infinite; }}
    @keyframes glide {{ to {{ stroke-dashoffset: -136; }} }}
    @keyframes march {{ to {{ stroke-dashoffset: -100; }} }}
    @keyframes comet {{
      0%, 100% {{ opacity: 0.78; }}
      14% {{ opacity: 1; }}
    }}
    {motion_off("")}
  </style>
  <rect width="1200" height="250" rx="22" fill="{PAPER}"/>
  <text class="kicker" x="28" y="36">STILL OPEN</text>
  <g transform="translate(16 52)">
    <rect width="380" height="180" rx="16" fill="{PANEL}" stroke="{LINE}"/>
    <rect class="trace" width="380" height="180" rx="16" pathLength="100"/>
    <text class="kicker" x="20" y="32">01</text>
    <text class="title" x="52" y="34">Return map</text>
    <path id="gap" class="flag" d="{gap_flag}"/>
    <path d="{gap_flag}" class="glint"/>
    <circle class="bead mover" r="3.1">
      <animateMotion dur="5.5s" repeatCount="indefinite">
        <mpath href="#gap" xlink:href="#gap"/>
      </animateMotion>
    </circle>
    <text class="body" x="20" y="142">Temperature, a third dimension,</text>
    <text class="limit" x="20" y="164">and a fatigue count.</text>
  </g>
  <g transform="translate(410 52)">
    <rect width="380" height="180" rx="16" fill="{PANEL}" stroke="{LINE}"/>
    <rect class="trace" width="380" height="180" rx="16" pathLength="100" style="animation-delay:.4s"/>
    <text class="kicker" x="20" y="32">02</text>
    <text class="title" x="52" y="34">The dent</text>
    <path class="steel" d="{arch}"/>
    <path class="dent" d="{dent}"/>
    <circle class="bead" cx="196" cy="52" r="2.6">
      <animate attributeName="opacity" values="0.3;1;0.3" dur="2.4s" repeatCount="indefinite"/>
    </circle>
    <text class="body" x="20" y="142">25.74% falls to 15.03% once dented.</text>
    <text class="limit" x="20" y="164">The comparison is still elastic.</text>
  </g>
  <g transform="translate(804 52)">
    <rect width="380" height="180" rx="16" fill="{PANEL}" stroke="{LINE}"/>
    <rect class="trace" width="380" height="180" rx="16" pathLength="100" style="animation-delay:.8s"/>
    <text class="kicker" x="20" y="32">03</text>
    <text class="title" x="52" y="34">The frame</text>
    {"".join(pips)}
    <text class="body" x="20" y="142">5.7% on 32 of 33 frames.</text>
    <text class="limit" x="20" y="164">NiTi costs 620.9 kgCO2e.</text>
  </g>
  <rect x="0.5" y="0.5" width="1199" height="249" rx="22" fill="none" stroke="{LINE}"/>
</svg>
'''


def tools() -> str:
    names = [
        "OpenSeesPy",
        "CalculiX",
        "Gmsh",
        "force density",
        "Python",
        "NumPy",
        "SciPy",
        "PyTorch",
        "pytest",
        "Three.js",
        "LaTeX",
    ]
    chips = []
    x = 28.0
    for name in names:
        w = 7.15 * len(name) + 22
        chips.append(
            f'<g class="chip">'
            f'<rect x="{x:.1f}" y="28" width="{w:.1f}" height="30" rx="15" fill="#101820" stroke="{LINE}"/>'
            f'<text class="label" x="{x + w / 2:.1f}" y="48">{name}</text>'
            f"</g>"
        )
        x += w + 8
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 84" role="img" aria-labelledby="tt td">
  <title id="tt">Toolbox</title>
  <desc id="td">OpenSeesPy, CalculiX, Gmsh, force density, Python, NumPy, SciPy, PyTorch, pytest, Three.js, and LaTeX.</desc>
  <defs>
    <clipPath id="rail"><rect width="1200" height="84" rx="18"/></clipPath>
    <linearGradient id="pass" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{HOT}" stop-opacity="0"/>
      <stop offset="0.5" stop-color="{HOT_SOFT}" stop-opacity="0.55"/>
      <stop offset="1" stop-color="{HOT}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    .label {{ fill: {INK}; font-family: {MONO}; font-size: 12px; text-anchor: middle; }}
    .sheen {{ opacity: 0.85; }}
    {motion_off("")}
  </style>
  <g clip-path="url(#rail)">
    <rect width="1200" height="84" fill="{PAPER}"/>
    {"".join(chips)}
    <rect class="sheen mover" y="28" width="70" height="30" fill="url(#pass)">
      <animate attributeName="x" values="-80;1220" dur="5.5s" repeatCount="indefinite"/>
    </rect>
  </g>
  <rect x="0.5" y="0.5" width="1199" height="83" rx="18" fill="none" stroke="{LINE}"/>
</svg>
'''


def main() -> None:
    ASSETS.mkdir(exist_ok=True)
    boards = {
        "hero.svg": hero(),
        "work.svg": work(),
        "open.svg": open_board(),
        "tools.svg": tools(),
    }
    blob = "\n".join(boards.values())
    missing = [token for token in LOCKED if token not in blob]
    if missing:
        raise SystemExit("missing figures: " + ", ".join(missing))
    if "\u2014" in blob:
        raise SystemExit("em dash in a board")
    for name, text in boards.items():
        ET.fromstring(text)
        (ASSETS / name).write_text(text, encoding="utf-8", newline="\n")
    print("[ok]", " ".join(f"assets/{name}" for name in boards))


if __name__ == "__main__":
    main()
