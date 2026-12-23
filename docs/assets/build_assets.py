#!/usr/bin/env python3
"""Build Novium Agent Skill visual assets (logo, GIFs, social preview, diagram).

Pure Pillow — no network, no paid tools. Run from the repo root:

    py -3 docs/assets/build_assets.py

Outputs (docs/assets/):
    logo-nas.svg, logo-nas.png, logo-nas-512.png, logo-nas.ico, logo-nas.gif
    social-preview.png, architecture.png, agent-skill-demo.gif
"""
from __future__ import annotations

import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent

# ----------------------------------------------------------------------------
# Palette
# ----------------------------------------------------------------------------
BG0 = (8, 12, 26)
BG1 = (13, 20, 42)
INDIGO = (99, 102, 241)
VIOLET = (139, 92, 246)
CYAN = (34, 211, 238)
SKY = (56, 189, 248)
EMERALD = (52, 211, 153)
AMBER = (251, 191, 36)
ROSE = (251, 113, 133)
TEXT = (230, 237, 243)
MUTED = (139, 148, 158)
TERM_BG = (13, 17, 23)
TERM_BAR = (22, 27, 34)

FONT_DIR = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    candidates = [FONT_DIR / name, Path("/usr/share/fonts/truetype/dejavu") / name]
    for p in candidates:
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def ui_b(size: int):
    return font("segoeuib.ttf", size)


def ui_r(size: int):
    return font("segoeui.ttf", size)


def ui_l(size: int):
    return font("segoeuil.ttf", size)


def mono(size: int, bold: bool = False):
    return font("consolab.ttf" if bold else "consola.ttf", size)


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(len(a)))


def vgradient(size, top, bottom, horizontal=False):
    w, h = size
    img = Image.new("RGB", size, top)
    px = img.load()
    n = w if horizontal else h
    for i in range(n):
        c = lerp(top, bottom, i / max(1, n - 1))
        if horizontal:
            for y in range(h):
                px[i, y] = c
        else:
            for x in range(w):
                px[x, i] = c
    return img


def glow_layer(size, draw_fn, color, blur, alpha=255):
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    draw_fn(d, color + (alpha,))
    return layer.filter(ImageFilter.GaussianBlur(blur))


def hex_points(cx, cy, r, rot_deg=-90):
    return [
        (cx + r * math.cos(math.radians(rot_deg + 60 * i)),
         cy + r * math.sin(math.radians(rot_deg + 60 * i)))
        for i in range(6)
    ]


# ----------------------------------------------------------------------------
# Logo
# ----------------------------------------------------------------------------
def render_logo(size: int = 512, t: float = 0.0, ss: int = 2) -> Image.Image:
    """Render the Novium Agent Skill logo. t in [0,1) drives subtle animation."""
    S = size * ss
    cx = cy = S / 2
    R = S * 0.40
    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    pulse = 0.5 + 0.5 * math.sin(t * math.tau)

    # outer glow
    def outer_glow(d, color):
        d.ellipse([cx - R * 1.15, cy - R * 1.15, cx + R * 1.15, cy + R * 1.15], fill=color)

    g = glow_layer((S, S), outer_glow, lerp(INDIGO, CYAN, pulse), S * 0.055, alpha=110)
    canvas.alpha_composite(g)

    # hexagon gradient fill
    grad = vgradient((S, S), lerp(VIOLET, INDIGO, pulse * 0.4), CYAN)
    mask = Image.new("L", (S, S), 0)
    md = ImageDraw.Draw(mask)
    pts = hex_points(cx, cy, R)
    md.polygon(pts, fill=255)
    # round the corners by stroking the same polygon (dup the first vertex to close cleanly)
    md.line(pts + [pts[0]], fill=255, width=int(R * 0.16), joint="curve")
    # avoid a notch at the start vertex: stamp a cap circle there
    cap_w = int(R * 0.08)
    md.ellipse([pts[0][0] - cap_w, pts[0][1] - cap_w, pts[0][0] + cap_w, pts[0][1] + cap_w], fill=255)
    canvas.paste(grad, (0, 0), mask)

    # inner dark hexagon
    inner_pts = hex_points(cx, cy, R * 0.80)
    inner = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    idraw = ImageDraw.Draw(inner)
    idraw.polygon(inner_pts, fill=(10, 15, 32, 255))
    # inner stroke glow
    idraw.line(inner_pts + [inner_pts[0]], fill=(56, 189, 248, 255),
               width=max(2, int(R * 0.035)), joint="curve")
    canvas.alpha_composite(inner)

    # route "N" glyph: four nodes + three segments
    n = [
        (cx - 0.285 * R, cy + 0.315 * R),  # A bottom-left
        (cx - 0.285 * R, cy - 0.315 * R),  # B top-left
        (cx + 0.285 * R, cy + 0.315 * R),  # C bottom-right
        (cx + 0.285 * R, cy - 0.315 * R),  # D top-right
    ]

    def draw_path(d, color, width):
        d.line([n[0], n[1], n[2], n[3]], fill=color, width=width, joint="curve")

    path_glow = glow_layer((S, S), lambda d, c: draw_path(d, c, int(R * 0.14)),
                           lerp(SKY, CYAN, pulse), S * 0.035, alpha=180)
    canvas.alpha_composite(path_glow)
    core = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    cd = ImageDraw.Draw(core)
    draw_path(cd, (224, 242, 254, 255), int(R * 0.075))
    canvas.alpha_composite(core)

    node_cols = [INDIGO, SKY, EMERALD, AMBER]
    for i, (px, py) in enumerate(n):
        k = (t * 4 - i) % 1.0
        local = 0.55 + 0.45 * math.cos(k * math.tau) ** 2
        col = lerp(node_cols[i], (255, 255, 255), 0.35 + 0.35 * local)
        rad = R * (0.075 + 0.02 * local)
        node_layer = glow_layer((S, S),
                                lambda d, c, px=px, py=py, rad=rad: d.ellipse(
                                    [px - rad * 2.2, py - rad * 2.2, px + rad * 2.2, py + rad * 2.2], fill=c),
                                col, S * 0.025, alpha=int(140 + 80 * local))
        canvas.alpha_composite(node_layer)
        nd = ImageDraw.Draw(canvas)
        nd.ellipse([px - rad, py - rad, px + rad, py + rad], fill=col + (255,))
        nd.ellipse([px - rad * 0.38, py - rad * 0.38, px + rad * 0.38, py + rad * 0.38],
                   fill=(255, 255, 255, 255))

    # orbiting spark dots
    orbit = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    od = ImageDraw.Draw(orbit)
    orbit_r = R * 1.02
    for i in range(18):
        a = math.radians(t * 360 + i * 20)
        ox = cx + orbit_r * math.cos(a)
        oy = cy + orbit_r * math.sin(a)
        strength = 0.25 + 0.75 * ((i % 9) / 9)
        rad = R * 0.024 * (0.6 + 0.7 * strength)
        col = lerp(INDIGO, CYAN, (i % 9) / 9)
        od.ellipse([ox - rad, oy - rad, ox + rad, oy + rad], fill=col + (int(120 + 110 * strength),))
    canvas.alpha_composite(orbit.filter(ImageFilter.GaussianBlur(S * 0.004)))

    return canvas.resize((size, size), Image.LANCZOS)


def build_logos():
    # static PNG (transparent)
    for size, name in [(1024, "logo-nas.png"), (512, "logo-nas-512.png")]:
        render_logo(size, t=0.25).save(HERE / name, optimize=True)

    # ICO (multi-size)
    ico_src = render_logo(256, t=0.25)
    ico_src.save(HERE / "logo-nas.ico", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])

    # Animated GIF
    frames = []
    colors = 64
    n_frames = 32
    for i in range(n_frames):
        fr = render_logo(256, t=i / n_frames, ss=2).convert("RGBA")
        bg = Image.new("RGBA", fr.size, (0, 0, 0, 0))
        bg.alpha_composite(fr)
        frames.append(bg.convert("P", palette=Image.Palette.ADAPTIVE, colors=colors))
    frames[0].save(HERE / "logo-nas.gif", save_all=True, append_images=frames[1:],
                   duration=60, loop=0, optimize=True, disposal=2)

    write_svg()


def write_svg():
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" aria-label="Novium Agent Skill logo">
  <defs>
    <linearGradient id="ring" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#8b5cf6"/>
      <stop offset="0.5" stop-color="#6366f1"/>
      <stop offset="1" stop-color="#22d3ee"/>
    </linearGradient>
    <linearGradient id="n" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#a5b4fc"/>
      <stop offset="0.5" stop-color="#e0f2fe"/>
      <stop offset="1" stop-color="#67e8f9"/>
    </linearGradient>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="10" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <g filter="url(#glow)">
    <polygon points="256,37 446,146 446,366 256,475 66,366 66,146" fill="url(#ring)" stroke="url(#ring)" stroke-width="26" stroke-linejoin="round"/>
  </g>
  <polygon points="256,94 400,178 400,334 256,418 112,334 112,178" fill="#0a0f20" stroke="#38bdf8" stroke-width="6" stroke-linejoin="round"/>
  <g filter="url(#glow)">
    <polyline points="176,316 176,196 336,316 336,196" fill="none" stroke="#67e8f9" stroke-width="26" stroke-linecap="round" stroke-linejoin="round" opacity="0.55"/>
    <polyline points="176,316 176,196 336,316 336,196" fill="none" stroke="url(#n)" stroke-width="16" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <g>
    <circle cx="176" cy="316" r="20" fill="#818cf8"/><circle cx="176" cy="316" r="8" fill="#fff"/>
    <circle cx="176" cy="196" r="20" fill="#38bdf8"/><circle cx="176" cy="196" r="8" fill="#fff"/>
    <circle cx="336" cy="316" r="20" fill="#34d399"/><circle cx="336" cy="316" r="8" fill="#fff"/>
    <circle cx="336" cy="196" r="20" fill="#fbbf24"/><circle cx="336" cy="196" r="8" fill="#fff"/>
  </g>
  <g fill="none" stroke="url(#ring)" stroke-linecap="round" opacity="0.55">
    <circle cx="256" cy="256" r="235" stroke-width="3" stroke-dasharray="2 24"/>
  </g>
</svg>
"""
    (HERE / "logo-nas.svg").write_text(svg, encoding="utf-8")


# ----------------------------------------------------------------------------
# Shared helpers for flat graphics
# ----------------------------------------------------------------------------
def dotted_background(w, h, base=BG0, step=36):
    img = Image.new("RGB", (w, h), base)
    d = ImageDraw.Draw(img)
    # subtle vertical gradient
    for y in range(h):
        c = lerp((10, 15, 32), (13, 20, 42), y / max(1, h - 1))
        d.line([(0, y), (w, y)], fill=c)
    for y in range(0, h, step):
        for x in range(0, w, step):
            if (x // step + y // step) % 2 == 0:
                d.point((x, y), fill=(40, 52, 92))
    return img


def blob(img, cx, cy, rx, ry, color, blur=140, alpha=95):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(layer) if img.mode == "RGBA" else img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))


def text_w(d, s, f):
    box = d.textbbox((0, 0), s, font=f)
    return box[2] - box[0]


def center_text(d, cx, y, s, f, fill):
    w = text_w(d, s, f)
    d.text((cx - w / 2, y), s, font=f, fill=fill)


# ----------------------------------------------------------------------------
# Social preview (1280x640)
# ----------------------------------------------------------------------------
def build_social_preview():
    W, H = 1280, 640
    img = dotted_background(W, H).convert("RGBA")
    blob(img, 150, 560, 360, 300, INDIGO, blur=150, alpha=115)
    blob(img, 1120, 110, 380, 280, CYAN, blur=160, alpha=80)

    logo = render_logo(300, t=0.25)
    img.alpha_composite(logo, (74, 170))

    d = ImageDraw.Draw(img)
    x = 430
    d.text((x, 96), "OPEN-SOURCE AGENT INFRASTRUCTURE", font=ui_b(20), fill=CYAN)
    d.text((x, 136), "Novium Agent Skill", font=ui_b(74), fill=(255, 255, 255))
    d.text((x, 242), "Route-first operator skill for coding agents.", font=ui_r(31), fill=(203, 213, 225))
    d.text((x, 290), "11 specialist skills · cited memory · A/B harness", font=ui_r(25), fill=MUTED)

    chips = [
        ("105/105 mock A/B", EMERALD),
        ("+93 pts compliance", CYAN),
        ("11 specialist skills", (165, 180, 252)),
        ("8+ agents", (196, 181, 253)),
    ]
    cf = ui_b(19)
    cx, cy = x, 370
    for label, col in chips:
        tw = text_w(d, label, cf)
        w = tw + 26
        if cx + w > W - 48:
            cx = x
            cy += 54
        d.rounded_rectangle([cx, cy, cx + w, cy + 42], radius=21,
                            fill=(col[0] // 5, col[1] // 5, col[2] // 5, 230),
                            outline=col + (190,), width=2)
        d.text((cx + 13, cy + 9), label, font=cf, fill=lerp(col, (255, 255, 255), 0.35))
        cx += w + 12

    # stat strip
    stats = [("105/105", "mock A/B pass"), ("0.23 ms", "memory recall"), ("956", "token prefix"), ("$0", "local inference")]
    sx = x
    for val, lab in stats:
        d.text((sx, 484), val, font=ui_b(30), fill=(255, 255, 255))
        d.text((sx, 524), lab, font=ui_r(17), fill=MUTED)
        sx += 196

    d.line([(x, 574), (W - 48, 574)], fill=(45, 58, 104), width=2)
    d.text((x, 588), "github.com/Invarisum/Novium-Agent-skill", font=mono(23, True), fill=(148, 163, 184))
    rtext = "MIT · by Invarisum"
    d.text((W - 48 - text_w(d, rtext, ui_r(23)), 588), rtext, font=ui_r(23), fill=(148, 163, 184))

    img.convert("RGB").save(HERE / "social-preview.png", optimize=True)


# ----------------------------------------------------------------------------
# Architecture / how-it-works diagram (1400x620)
# ----------------------------------------------------------------------------
def wrap_text(d, text, f, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(d, trial, f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def build_architecture():
    W, H = 1400, 620
    img = dotted_background(W, H).convert("RGBA")
    blob(img, 120, 60, 300, 220, VIOLET, blur=140, alpha=70)
    blob(img, 1280, 560, 320, 240, CYAN, blur=150, alpha=60)
    d = ImageDraw.Draw(img)

    d.text((70, 44), "HOW IT WORKS", font=ui_b(20), fill=CYAN)
    d.text((70, 74), "One request. One specialist skill. Cited, verified output.", font=ui_b(40), fill=(255, 255, 255))

    cards = [
        ("1", "You ask", "Any coding task, in your own words.", INDIGO, "ask"),
        ("2", "Route", "Router scores 11 specialists in ~1 ms; threshold 0.35 picks one.", SKY, "route"),
        ("3", "Load one skill", "Only the matching SKILL.md loads — progressive disclosure, not a prompt dump.", VIOLET, "skill"),
        ("4", "Recall", "Cited past decisions and learnings in 0.23 ms, 46–120 tokens.", EMERALD, "recall"),
        ("5", "Verify & ship", "Harness checks evidence and gates output: 105/105 green.", AMBER, "check"),
    ]
    pad, gap, top, ch = 56, 26, 150, 286
    cw = (W - pad * 2 - gap * 4) / 5
    for i, (num, title, body, col, icon) in enumerate(cards):
        x0 = pad + i * (cw + gap)
        y0 = top
        d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=20,
                            fill=(17, 24, 47, 235), outline=lerp(col, BG0, 0.35) + (255,), width=2)
        # top accent line
        d.rounded_rectangle([x0 + 20, y0 + 18, x0 + 68, y0 + 24], radius=3, fill=col)
        d.text((x0 + 22, y0 + 38), num, font=ui_b(22), fill=col)
        # icon (simple geometric mark, right side)
        ix, iy = x0 + cw - 50, y0 + 48
        if icon == "ask":
            d.ellipse([ix - 18, iy - 18, ix + 18, iy + 18], outline=col, width=4)
            d.ellipse([ix - 6, iy - 6, ix + 6, iy + 6], fill=col)
        elif icon == "route":
            d.line([(ix - 20, iy), (ix, iy)], fill=col, width=4)
            d.line([(ix, iy), (ix + 16, iy - 14)], fill=col, width=4)
            d.line([(ix, iy), (ix + 16, iy + 14)], fill=col, width=4)
            for p in [(ix - 20, iy), (ix + 16, iy - 14), (ix + 16, iy + 14)]:
                d.ellipse([p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5], fill=col)
        elif icon == "skill":
            d.rounded_rectangle([ix - 16, iy - 20, ix + 16, iy + 20], radius=5, outline=col, width=4)
            d.line([(ix - 8, iy - 6), (ix + 8, iy - 6)], fill=col, width=3)
            d.line([(ix - 8, iy + 4), (ix + 4, iy + 4)], fill=col, width=3)
        elif icon == "recall":
            d.ellipse([ix - 18, iy - 18, ix + 18, iy + 18], outline=col, width=4)
            d.arc([ix - 10, iy - 10, ix + 10, iy + 10], 200, 340, fill=col, width=3)
            d.ellipse([ix - 4, iy - 4, ix + 4, iy + 4], fill=col)
        else:
            d.line([(ix - 18, iy), (ix - 5, iy + 13), (ix + 18, iy - 13)], fill=col, width=5, joint="curve")

        d.text((x0 + 22, y0 + 92), title, font=ui_b(27), fill=(255, 255, 255))
        ty = y0 + 138
        bf = ui_r(18)
        for line in wrap_text(d, body, bf, cw - 44):
            d.text((x0 + 22, ty), line, font=bf, fill=(190, 202, 224))
            ty += 27

        if i < 4:
            ax = x0 + cw + gap / 2
            ay = y0 + ch / 2
            d.line([(ax - 7, ay - 9), (ax + 2, ay), (ax - 7, ay + 9)], fill=(100, 116, 160), width=3, joint="curve")

    # example strip
    ex_y = 462
    d.rounded_rectangle([pad, ex_y, W - pad, ex_y + 54], radius=14,
                        fill=(15, 22, 44, 235), outline=(45, 58, 104, 255), width=2)
    ex_ty = ex_y + 13
    d.text((pad + 22, ex_ty), "$", font=mono(24, True), fill=EMERALD)
    cmd = 'route-score.py "build a REST API"'
    cmd_x = pad + 48
    d.text((cmd_x, ex_ty), cmd, font=mono(24), fill=TEXT)
    arrow_x = cmd_x + text_w(d, cmd, mono(24)) + 24
    d.text((arrow_x, ex_ty), "→", font=mono(24, True), fill=CYAN)
    d.text((arrow_x + 38, ex_ty), "qa 0.40  →  loads qa skill  →  verified ship", font=mono(24, True), fill=CYAN)
    # agents footer
    foot = "Claude Code · OpenCode · Cursor · Windsurf · Codex · Copilot · Gemini · Cline"
    center_text(d, W / 2, 552, foot, ui_r(20), (166, 178, 200))
    center_text(d, W / 2, 586, "Zero config · offline-capable local tier · MIT licensed", ui_r(17), MUTED)

    img.convert("RGB").save(HERE / "architecture.png", optimize=True)


# ----------------------------------------------------------------------------
# Terminal demo GIF (1000x580)
# ----------------------------------------------------------------------------
def build_demo_gif():
    W, H = 1000, 590
    bar_h = 46
    pad_x, pad_y = 30, 22
    line_h = 32
    f_cmd = mono(21, True)
    f_out = mono(20)
    f_prompt = mono(21, True)

    scenes = [
        {
            "cmd": "node bin/install.mjs --all",
            "out": [
                ("Novium Skill System installer v1.1-b1", MUTED),
                ("Packs: core, design, release, ops, dev-tools, gbrain", TEXT),
                ("  memory store ready: .novium/memory/", EMERALD),
                ("  install complete. 18 skills active", EMERALD),
            ],
        },
        {
            "cmd": 'python .skill/bin/route-score.py "build a REST API"',
            "out": [
                ("qa  0.40", EMERALD),
                ("  → auto-routes to specialist skill qa (threshold 0.35)", CYAN),
            ],
        },
        {
            "cmd": "python .skill/skill_harness.py --provider mock",
            "out": [
                ("skill     105/105  (100%)   out-tok 7,077", EMERALD),
                ("baseline    7/105  (  7%)   out-tok 5,096", MUTED),
                ("delta     +93 pts             verdict: skill wins", CYAN),
            ],
        },
        {
            "cmd": "python .skill/bin/stress-test.py --model Qwen3-0.6B-Q4_K_M.gguf",
            "out": [
                ("10 adversarial cases × A/B · local CPU · $0", TEXT),
                ("PASS 3   BLOCKED 1   MODEL-LIMIT 5   LEAK 1", AMBER),
                ("leak tracked → runtime enforcement (roadmap E2)", MUTED),
            ],
        },
    ]

    def new_frame():
        img = Image.new("RGB", (W, H), BG0)
        # soft backdrop
        img_rgba = img.convert("RGBA")
        blob(img_rgba, 120, 560, 420, 300, INDIGO, blur=150, alpha=75)
        blob(img_rgba, 900, 60, 400, 260, CYAN, blur=150, alpha=55)
        img = img_rgba.convert("RGB")
        d = ImageDraw.Draw(img)
        # terminal window
        x0, y0, x1, y1 = 24, 20, W - 24, H - 20
        # shadow
        shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rounded_rectangle([x0 + 6, y0 + 12, x1 + 6, y1 + 12], radius=18, fill=(0, 0, 0, 140))
        img = Image.alpha_composite(img.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(14))).convert("RGB")
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=TERM_BG, outline=(48, 58, 84), width=2)
        d.rounded_rectangle([x0, y0, x1, y0 + bar_h], radius=16, fill=TERM_BAR)
        d.rectangle([x0 + 1, y0 + bar_h - 12, x1 - 1, y0 + bar_h], fill=TERM_BAR)
        d.line([(x0, y0 + bar_h), (x1, y0 + bar_h)], fill=(40, 48, 66), width=1)
        for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
            d.ellipse([x0 + 18 + i * 22, y0 + 15, x0 + 32 + i * 22, y0 + 29], fill=c)
        title = "novium-agent-skill — terminal"
        d.text(((W - text_w(d, title, ui_r(17))) / 2, y0 + 12), title, font=ui_r(17), fill=(130, 145, 170))
        return img

    def render_terminal(committed, current_cmd, partial_out, cursor_on):
        img = new_frame()
        d = ImageDraw.Draw(img)
        lines = []  # (text, color, bold_prefix)
        for cmd, out_lines in committed:
            lines.append(("$ " + cmd, TEXT))
            lines.extend(out_lines)
        if current_cmd is not None:
            lines.append(("$ " + current_cmd, TEXT))
            lines.extend(partial_out)

        max_lines = int((H - 40 - bar_h - pad_y * 2) / line_h)
        # keep prompt visible: trim from top if needed
        start = max(0, len(lines) - max_lines)
        visible = lines[start:]
        y = 20 + bar_h + pad_y
        for i, (text, col) in enumerate(visible):
            x = 24 + pad_x
            if text.startswith("$ "):
                d.text((x, y), "$", font=f_prompt, fill=EMERALD)
                d.text((x + 20, y), text[2:], font=f_cmd, fill=(240, 246, 252))
            else:
                is_arrow = text.lstrip().startswith("→")
                d.text((x, y), text, font=f_out, fill=col)
            y += line_h
        # cursor at end of command line
        if current_cmd is not None and cursor_on:
            last_idx = len(visible) - 1
            for i in range(len(visible) - 1, -1, -1):
                if visible[i][0].startswith("$ "):
                    last_idx = i
                    break
            cy = 20 + bar_h + pad_y + last_idx * line_h
            prefix = "$ " + current_cmd
            tx = 24 + pad_x + text_w(d, prefix, f_cmd) + 3
            d.rectangle([tx, cy + 2, tx + 11, cy + 25], fill=CYAN)
        return img

    frames, durations = [], []

    def add(img, ms):
        frames.append(img.convert("P", palette=Image.Palette.ADAPTIVE, colors=64))
        durations.append(ms)

    committed = []
    for si, sc in enumerate(scenes):
        cmd = sc["cmd"]
        # typing
        step = 3
        for i in range(step, len(cmd) + step, step):
            add(render_terminal(committed, cmd[: min(i, len(cmd))], [], cursor_on=True), 32)
        add(render_terminal(committed, cmd, [], cursor_on=False), 140)
        # output reveal
        out_so_far = []
        for line in sc["out"]:
            out_so_far.append(line)
            add(render_terminal(committed, cmd, list(out_so_far), cursor_on=False), 110)
        add(render_terminal(committed, cmd, list(out_so_far), cursor_on=True), 1300)
        committed.append((cmd, list(out_so_far)))

    # final brand card
    card = dotted_background(W, H).convert("RGBA")
    blob(card, 130, 520, 380, 280, INDIGO, blur=140, alpha=115)
    blob(card, 880, 80, 380, 260, CYAN, blur=150, alpha=80)
    logo = render_logo(220, t=0.25)
    card.alpha_composite(logo, ((W - 220) // 2, 58))
    d = ImageDraw.Draw(card)
    center_text(d, W / 2, 300, "Novium Agent Skill", ui_b(48), (255, 255, 255))
    center_text(d, W / 2, 364, "Route first. Verify always.", ui_r(27), CYAN)
    chips = ["105/105 mock A/B", "+93 pts compliance", "11 specialist skills", "8+ agents", "MIT"]
    cf = ui_b(18)
    widths = [text_w(d, c, cf) + 30 for c in chips]
    gap = 10
    total = sum(widths) + gap * (len(chips) - 1)
    cx = (W - total) / 2
    cols = [EMERALD, CYAN, (165, 180, 252), (196, 181, 253), AMBER]
    for c, w, col in zip(chips, widths, cols):
        d.rounded_rectangle([cx, 424, cx + w, 462], radius=19,
                            fill=(col[0] // 5, col[1] // 5, col[2] // 5), outline=col, width=2)
        d.text((cx + 15, 431), c, font=cf, fill=lerp(col, (255, 255, 255), 0.35))
        cx += w + gap
    center_text(d, W / 2, 500, "github.com/Invarisum/Novium-Agent-skill", mono(23, True), (148, 163, 184))
    center_text(d, W / 2, 536, "node bin/install.mjs --all  ·  MIT  ·  by Invarisum", ui_r(19), MUTED)
    add(card.convert("RGB"), 3200)

    # common palette to reduce size: quantize via adaptive on contact sheet? FastOctree per-frame is fine.
    frames[0].save(HERE / "agent-skill-demo.gif", save_all=True, append_images=frames[1:],
                   duration=durations, loop=0, optimize=True, disposal=2)


def main():
    HERE.mkdir(parents=True, exist_ok=True)
    print("building logos...")
    build_logos()
    print("building social preview...")
    build_social_preview()
    print("building architecture diagram...")
    build_architecture()
    print("building terminal demo gif...")
    build_demo_gif()
    for p in sorted(HERE.glob("*")):
        if p.is_file() and p.name != "build_assets.py" and p.name != "README.md":
            print(f"  {p.name:24s} {p.stat().st_size/1024:8.1f} KB")


if __name__ == "__main__":
    main()
