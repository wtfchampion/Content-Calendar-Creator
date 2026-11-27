"""
==========================================================================
 CHAMP STUDIO  -  CONTENT CALENDAR BUILDER PRO   (GUI + CLI)
==========================================================================
 Run GUI:   python main.py
 Run CLI:   python main.py --cli

 Requirements:
        pip install playwright pillow
        python -m playwright install chromium  (if Edge/Chrome is not installed)
==========================================================================
"""
import base64, calendar, datetime, html, io, json, math, os, queue, random, sys, textwrap, threading

# ==========================================================================
#                     T H E M E S   &   P R E S E T S
# ==========================================================================
CANVAS_THEMES = {
    "Champ Gold (Classic)": {
        "bg_mode": "light",
        "bg1": "#FFE266", "bg2": "#FFCE1B", "bg3": "#E5B400",
        "accent": "#FFCE1B", "surface": "#0B0B0B", "surface_text": "#FFFFFF",
        "ink": "#0B0B0B", "glow": "#FFF3B0", "vig": "#7A5500",
        "pattern": "dots", "bg_art": "slashes"
    },
    "Cyber Neon (Dark)": {
        "bg_mode": "dark",
        "bg1": "#111625", "bg2": "#090C15", "bg3": "#05070D",
        "accent": "#00F0FF", "surface": "#161D30", "surface_text": "#FFFFFF",
        "ink": "#F0F4FF", "glow": "#00F0FF", "vig": "#000000",
        "pattern": "circuit", "bg_art": "rings"
    },
    "Obsidian Crimson (Dark)": {
        "bg_mode": "dark",
        "bg1": "#1A0D10", "bg2": "#0D0708", "bg3": "#050303",
        "accent": "#FF2A4B", "surface": "#1F1114", "surface_text": "#FFFFFF",
        "ink": "#F8F9FA", "glow": "#FF2A4B", "vig": "#000000",
        "pattern": "slashes", "bg_art": "corner_beams"
    },
    "Emerald Matrix (Dark)": {
        "bg_mode": "dark",
        "bg1": "#0B1F17", "bg2": "#06120D", "bg3": "#030906",
        "accent": "#10FF88", "surface": "#0F291E", "surface_text": "#FFFFFF",
        "ink": "#E6FFF2", "glow": "#10FF88", "vig": "#000000",
        "pattern": "hex", "bg_art": "prism"
    },
    "Royal Ultraviolet (Dark)": {
        "bg_mode": "dark",
        "bg1": "#1B1230", "bg2": "#100A1F", "bg3": "#080510",
        "accent": "#B86BFF", "surface": "#23173D", "surface_text": "#FFFFFF",
        "ink": "#F5EBFF", "glow": "#B86BFF", "vig": "#000000",
        "pattern": "dots", "bg_art": "rings"
    },
    "Arctic Frost (Light)": {
        "bg_mode": "light",
        "bg1": "#FFFFFF", "bg2": "#EEF4FA", "bg3": "#DCE7F2",
        "accent": "#0066FF", "surface": "#0F172A", "surface_text": "#FFFFFF",
        "ink": "#0F172A", "glow": "#BAE6FD", "vig": "#94A3B8",
        "pattern": "grid", "bg_art": "prism"
    },
    "Sunset Blaze (Warm)": {
        "bg_mode": "light",
        "bg1": "#FF9E5E", "bg2": "#FF6B35", "bg3": "#D94814",
        "accent": "#FFE66D", "surface": "#140C08", "surface_text": "#FFFFFF",
        "ink": "#140C08", "glow": "#FFD166", "vig": "#591C06",
        "pattern": "waves", "bg_art": "slashes"
    },
    "Custom": None
}

EVENT_THEMES = {
    "yellow": "#FFCE1B", "green": "#2CFF6B", "cyan": "#18D0FF", "purple": "#B58CFF",
    "red": "#FF2C2C", "orange": "#FF8A1B", "pink": "#FF3DAE", "white": "#FFFFFF",
    "gold": "#F59E0B", "mint": "#00E5A8", "cobalt": "#3B82F6", "rose": "#FB7185"
}

# ==========================================================================
#                               C O N F I G
# ==========================================================================
CONFIG = dict(
    output="Champ_Studio_Content_Calendar.png",
    out_width=1980,
    out_height=0,            # 0 = Auto height based on rows (1280 for 4 rows)
    scale=1,
    year=2026,
    month=12,
    logo_path="logo_white_transparent_1024x1024.png",
    canvas_theme="Champ Gold (Classic)",
    main_color="#FFCE1B",
    bg_color_1="auto",       # "auto" or #HEX
    bg_color_2="auto",       # "auto" or #HEX
    bg_gradient_dir="diag",  # "diag" | "vert" | "horiz" | "radial"
    bg_pattern="dots",       # "dots" | "grid" | "hex" | "circuit" | "waves" | "cross" | "slashes" | "none"
    bg_art="slashes",        # "slashes" | "rings" | "corner_beams" | "prism" | "none"
    weekend=(5, 6),

    # ---------------- Texts ----------------
    top_title="CHAMP STUDIO",
    main_title="CONTENT CALENDAR",
    tagline=["PLAN", "CREATE", "DELIVER"],
    panel_line="ONE MONTH.",
    panel_line_accent="BIG PLANS.",
    notice=("OFFICIAL CHAMP STUDIO WORK SCHEDULE  //  EVERY EVENT BELOW IS OUR "
            "PLANNED RELEASE & CONTENT WINDOW FOR THE MONTH"),
    footer_left="CHAMP STUDIO",
    footer_center="ALL DATES ARE OUR OFFICIAL WORK SCHEDULE  •  SUBJECT TO CHANGE",
    footer_right="STAY UPDATED!",

    # ---------------- Section Styles ----------------
    frame_style="chamfer",       # "chamfer" | "tech" | "double" | "corners" | "rounded" | "none"
    header_style="classic",      # "classic" | "banner" | "cyber" | "split_line" | "minimal"
    date_panel_style="chamfer",  # "chamfer" | "glass" | "pill" | "badge" | "minimal"
    notice_style="chamfer",      # "chamfer" | "pill" | "tech" | "outline" | "minimal"
    grid_style="classic",        # "classic" | "cards" | "neon" | "glass_cols" | "minimal"
    bar_style="chamfer",         # "chamfer" | "chamfer2" | "cut4" | "rect" | "slant" | "arrow" | "pill"
    bar_skin="cyber_dark",       # "cyber_dark" | "glass" | "solid" | "neon_outline" | "striped"
    footer_style="chamfer",      # "chamfer" | "floating" | "bar" | "tech" | "minimal"
    watermark=True,
    header_logo_style="outline", # "outline" | "box" | "circle" | "hexagon" | "shield" | "cyber_hud" | "glow_badge" | "none"
    header_logo_color="auto",
    min_rows=4,
)

EVENTS = [
    dict(name="Champ Studio App", subtitle="UNIFIED HUB FOR ALL OUR APPS",
         start=1, end=9, theme="yellow", icon="logo", row=0),

    dict(name="WinTune", subtitle="SYSTEM OPTIMIZER UPDATE",
         start=4, end=7, theme="cyan", icon="gauge", row=1),

    dict(name="Champ DNS POW", subtitle="DNS CHANGER UPDATE",
         start=8, end=12, theme="green", icon="leopard", row=1),

    dict(name="Secret Project", subtitle="CLASSIFIED  //  STAY TUNED...",
         start=12, end=20, theme="purple", icon="secret", row=2),

    dict(name="Download Manager", subtitle="FASTER. SMARTER.",
         start=22, end=30, theme="red", icon="download", row=3),
]

# ==========================================================================
#                     C O R E   E N G I N E   &   S V G
# ==========================================================================
esc = html.escape
BASE = os.path.dirname(os.path.abspath(__file__))
WARNINGS = []


def warn(msg):
    WARNINGS.append(msg)


def resolve(p):
    if not p or os.path.isabs(p) or os.path.exists(p):
        return p
    q = os.path.join(BASE, p)
    return q if os.path.exists(q) else p


def out_path(p):
    return p if os.path.isabs(p) else os.path.join(BASE, p)


W = 1980
X0 = 60
BODY_W = W - 2 * X0
BAR_H = 140
PITCH = 172
ROW0 = 432
DAY_Y, DAY_H = 346, 74
ICON_COUNTER = [0]


def is_hex(val):
    if not isinstance(val, str):
        return False
    val = val.strip()
    if len(val) != 7 or not val.startswith("#"):
        return False
    try:
        int(val[1:], 16)
        return True
    except ValueError:
        return False


def hex2rgb(h):
    h = h.lstrip("#")
    if len(h) != 6:
        return (255, 206, 27)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb2hex(c):
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(round(v)))) for v in c)


def mix(a, b, t):
    ca, cb = hex2rgb(a), hex2rgb(b)
    return rgb2hex([ca[i] * (1 - t) + cb[i] * t for i in range(3)])


def lum(h):
    r, g, b = [v / 255 for v in hex2rgb(h)]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def make_theme(main):
    return dict(
        main=main,
        dark=mix(main, "#000000", .90),
        dark2=mix(main, "#000000", .72),
        p1=mix(main, "#FFFFFF", .42),
        p2=main,
        ptxt="#0b0b0b" if lum(main) > .42 else "#FFFFFF",
        glow=.5
    )


def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def color_matrix(hexc):
    r, g, b = [v / 255 for v in hex2rgb(hexc)]
    return f"0 0 0 0 {r:.3f}  0 0 0 0 {g:.3f}  0 0 0 0 {b:.3f}  0 0 0 1 0"


def tint_filter(fid, hexc):
    return f'<filter id="{fid}" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="{color_matrix(hexc)}"/></filter>'


def dominant_color(path):
    import colorsys
    from PIL import Image
    im = Image.open(path).convert("RGBA")
    im.thumbnail((96, 96))
    data = im.tobytes()
    bins, tot, n = {}, [0, 0, 0], 0
    for i in range(0, len(data), 4):
        r, g, b, a = data[i:i + 4]
        if a < 128:
            continue
        n += 1
        tot[0] += r; tot[1] += g; tot[2] += b
        h, sat, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if sat < .28 or v < .25:
            continue
        k, wgt = int(h * 24) % 24, sat * v
        e = bins.setdefault(k, [0, 0, 0, 0])
        e[0] += wgt; e[1] += r * wgt; e[2] += g * wgt; e[3] += b * wgt
    if bins:
        w_, r, g, b = bins[max(bins, key=lambda k: bins[k][0])]
        col = rgb2hex((r / w_, g / w_, b / w_))
    elif n:
        col = rgb2hex((tot[0] / n, tot[1] / n, tot[2] / n))
    else:
        return None
    return mix(col, "#FFFFFF", .5) if lum(col) < .28 else col


def icon_color(e, accent):
    ic = e.get("icon")
    if ic == "logo":
        return e.get("logo_color") or accent
    if ic == "image":
        p = resolve(e.get("icon_image"))
        if p and os.path.exists(p):
            try:
                return dominant_color(p)
            except Exception as ex:
                warn(f"[!] Icon colour error: {ex}")
    return None


# ----------------------------------------------------------------- logo cache
_LOGO_CACHE = {"path": None, "mtime": None, "b64": None, "ar": 0.687}


def load_logo():
    p = resolve(CONFIG.get("logo_path", ""))
    if not p or not os.path.exists(p):
        _LOGO_CACHE.update({"path": p, "mtime": None, "b64": None, "ar": 0.687})
        return
    mtime = os.path.getmtime(p)
    if _LOGO_CACHE["path"] == p and _LOGO_CACHE["mtime"] == mtime:
        return
    try:
        from PIL import Image
        im = Image.open(p).convert("RGBA")
        bb = im.getchannel("A").getbbox()
        if bb:
            im = im.crop(bb)
        ar = im.width / max(1, im.height)
        buf = io.BytesIO()
        im.save(buf, "PNG")
        b64 = base64.b64encode(buf.getvalue()).decode()
        _LOGO_CACHE.update({"path": p, "mtime": mtime, "b64": b64, "ar": ar})
    except Exception as ex:
        warn(f"[!] Logo load error: {ex}")


def logo(x, y, h, filt="logoAccent", op=1):
    b64 = _LOGO_CACHE["b64"]
    if not b64:
        return ""
    w = h * _LOGO_CACHE["ar"]
    return (f'<image href="data:image/png;base64,{b64}" x="{f(x)}" y="{f(y)}" width="{f(w)}" '
            f'height="{f(h)}" filter="url(#{filt})" opacity="{op}"/>')


# ----------------------------------------------------------------- icons
def icon_logo(c):
    return logo(-50 * _LOGO_CACHE["ar"], -50, 100, "logoAccent") if _LOGO_CACHE["b64"] else ""


def icon_leopard(c):
    ICON_COUNTER[0] += 1
    i = f"lh{ICON_COUNTER[0]}"
    half = f'''<g id="{i}">
  <path d="M50 16 L40 18 L31 4 L21 24 L12 38 L6 51 L15 53 L9 67 L21 66 L18 80 L32 75 L42 89 L50 93 Z" fill="{c}" fill-opacity=".13"/>
  <path d="M50 16 L40 18 L31 4 L21 24 L12 38 L6 51 L15 53 L9 67 L21 66 L18 80 L32 75 L42 89 L50 93" fill="none" stroke="{c}" stroke-width="2.4"/>
  <path d="M32 11 L37 19 L26 23 Z" fill="{c}" fill-opacity=".55"/>
  <g stroke="{c}" stroke-width="1" opacity=".55" fill="none">
    <path d="M40 18 L43 42 M21 24 L27 39 M12 38 L27 39 M40 18 L27 39 M27 39 L15 53 M29 45 L21 66 M43 42 L43 57 M38 47 L41 77 M15 53 L29 45 M21 66 L38 47 M32 75 L41 77"/></g>
  <path d="M21 33 L46 38" stroke="{c}" stroke-width="2.4" fill="none"/>
  <path d="M26 39 L44 42 L38 48 L29 46 Z" fill="{c}"/>
  <path d="M36 40.5 L36 46.5" stroke="#021c0d" stroke-width="2.2"/>
  <path d="M50 38 L50 55" stroke="{c}" stroke-width="2"/>
  <path d="M50 55 L42 57 L50 66 Z" fill="{c}"/>
  <path d="M50 66 L50 72 L41 78 L32 75" fill="none" stroke="{c}" stroke-width="2.2"/>
  <g fill="{c}"><circle cx="44" cy="24" r="1.8"/><circle cx="38" cy="27.5" r="1.8"/><circle cx="31.5" cy="30" r="1.8"/><circle cx="45" cy="31" r="1.5"/>
    <circle cx="17" cy="47" r="1.7"/><circle cx="13" cy="58" r="1.7"/><circle cx="21" cy="59" r="1.7"/><circle cx="24" cy="70" r="1.6"/>
    <circle cx="37" cy="62" r="1.1"/><circle cx="33" cy="66" r="1.1"/><circle cx="38" cy="69" r="1.1"/></g>
  <g fill="#021c0d" stroke="{c}" stroke-width="1.2"><circle cx="31" cy="4" r="1.9"/><circle cx="12" cy="38" r="1.9"/><circle cx="6" cy="51" r="1.9"/><circle cx="9" cy="67" r="1.9"/><circle cx="18" cy="80" r="1.9"/><circle cx="42" cy="89" r="1.9"/></g>
</g>'''
    return (f'<g transform="translate(-50,-50)"><defs>{half}</defs><use href="#{i}"/>'
            f'<use href="#{i}" transform="translate(100,0) scale(-1,1)"/></g>')


def icon_gauge(c):
    s = f'<g transform="scale(.9)"><g fill="none" stroke="{c}" stroke-linecap="round">'
    s += '<path d="M-33 24 A42 42 0 1 1 33 24" stroke-width="5"/>'
    for i in range(9):
        a = math.radians(225 - i * 33.75)
        s += (f'<line x1="{33*math.cos(a):.1f}" y1="{-33*math.sin(a):.1f}" x2="{28*math.cos(a):.1f}" '
              f'y2="{-28*math.sin(a):.1f}" stroke-width="2.4"/>')
    s += '<path d="M0 4 L17 -20" stroke-width="5"/></g>'
    s += f'<circle r="7.5" fill="{c}"/><circle r="3" fill="#031826"/>'
    s += f'<path d="M-20 30 L-8 30 M-3 30 L10 30 M15 30 L20 30" stroke="{c}" stroke-width="3" stroke-linecap="round" opacity=".7"/></g>'
    return s


def icon_secret(c):
    s = f'<g fill="none" stroke="{c}" stroke-width="3.5">'
    for sx, sy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        s += f'<path d="M{sx*40} {sy*22} L{sx*40} {sy*40} L{sx*22} {sy*40}"/>'
    s += '</g>'
    s += (f'<text x="0" y="22" text-anchor="middle" font-family="Anton" font-size="66" fill="#fff" '
          f'style="filter:drop-shadow(0 0 8px {c})">?</text>')
    return s


def icon_download(c):
    s = '<g transform="scale(.86)">'
    n = 8
    for i in range(n):
        a = i * 360 / n
        pts = " ".join(f"{r*math.cos(math.radians(g)):.1f},{r*math.sin(math.radians(g)):.1f}"
                       for g, r in [(a - 16, 24), (a + 16, 24), (a + 38, 58)])
        s += f'<polygon points="{pts}" fill="{c}"/>'
    s += f'<circle r="26" fill="#1a0404" stroke="{c}" stroke-width="3"/>'
    s += '<path d="M0 -14 L0 6 M-10 -3 L0 8 L10 -3" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    s += '<path d="M-12 15 L12 15" stroke="#fff" stroke-width="4.5" stroke-linecap="round"/></g>'
    return s


def icon_bolt(c):
    return f'<polygon points="8,-48 -26,6 -4,6 -12,48 26,-12 4,-12" fill="{c}" stroke="{c}" stroke-width="3" stroke-linejoin="round"/>'


def icon_star(c):
    pts = []
    for i in range(10):
        r = 46 if i % 2 == 0 else 20
        a = math.radians(-90 + i * 36)
        pts.append(f"{r*math.cos(a):.1f},{r*math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{c}" fill-opacity=".25" stroke="{c}" stroke-width="4" stroke-linejoin="round"/>'


def icon_gear(c):
    pts = []
    for i in range(8):
        a = i * 45
        for g, r in [(a - 14, 36), (a - 9, 48), (a + 9, 48), (a + 14, 36)]:
            pts.append(f"{r*math.cos(math.radians(g)):.1f},{r*math.sin(math.radians(g)):.1f}")
    return (f'<polygon points="{" ".join(pts)}" fill="{c}" fill-opacity=".2" stroke="{c}" stroke-width="3.5" stroke-linejoin="round"/>'
            f'<circle r="15" fill="none" stroke="{c}" stroke-width="5"/>')


def icon_rocket(c):
    return (f'<g transform="rotate(35)"><path d="M0 -46 C18 -26 22 6 16 28 L-16 28 C-22 6 -18 -26 0 -46 Z" fill="{c}" fill-opacity=".25" stroke="{c}" stroke-width="3.5"/>'
            f'<polygon points="-16,14 -32,34 -14,28" fill="{c}"/><polygon points="16,14 32,34 14,28" fill="{c}"/>'
            f'<circle cx="0" cy="-10" r="9" fill="#0b0b0b" stroke="{c}" stroke-width="3"/>'
            f'<polygon points="-8,28 0,48 8,28" fill="#fff"/></g>')


def icon_crown(c):
    return (f'<polygon points="-40,26 -44,-16 -18,4 0,-28 18,4 44,-16 40,26" fill="{c}" fill-opacity=".25" stroke="{c}" stroke-width="3.8" stroke-linejoin="round"/>'
            f'<rect x="-40" y="30" width="80" height="8" rx="3" fill="{c}"/>')


def icon_fire(c):
    return (f'<path d="M0 -46 C22 -24 36 -4 28 22 C22 38 8 46 -6 46 C-24 46 -36 30 -30 10 C-26 -4 -14 -14 -12 -26 '
            f'C-6 -16 2 -16 0 -46 Z" fill="{c}" fill-opacity=".25" stroke="{c}" stroke-width="3.5" stroke-linejoin="round"/>'
            f'<path d="M0 -8 C10 4 14 16 8 28 C4 36 -8 36 -12 26 C-16 16 -8 4 0 -8 Z" fill="{c}"/>')


def icon_image(c, ev):
    p = resolve(ev.get("icon_image"))
    if not p or not os.path.exists(p):
        return ""
    from PIL import Image
    im = Image.open(p).convert("RGBA")
    ar = im.width / max(1, im.height)
    w, h = (96, 96 / ar) if ar >= 1 else (96 * ar, 96)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f'<image href="data:image/png;base64,{b64}" x="{-w/2:.1f}" y="{-h/2:.1f}" width="{w:.1f}" height="{h:.1f}"/>'


ICONS = {
    "logo": icon_logo, "leopard": icon_leopard, "gauge": icon_gauge, "secret": icon_secret,
    "download": icon_download, "bolt": icon_bolt, "star": icon_star, "gear": icon_gear,
    "rocket": icon_rocket, "crown": icon_crown, "fire": icon_fire
}
DEFAULT_DECO = {"logo": "chevrons", "secret": "editing", "download": "speed"}


# ----------------------------------------------------------------- decorations
def deco_editing(c, w):
    s = f'<g transform="translate({max(0, w-540)},0)" opacity=".6"><g fill="none" stroke="{c}" stroke-width="1.4" opacity=".55">'
    s += '<path d="M170 112 C 210 40, 270 130, 330 48" stroke-width="1.8"/><path d="M170 112 L196 62 M330 48 L296 100" stroke-dasharray="3 3"/>'
    s += f'<rect x="166" y="108" width="8" height="8" fill="{c}"/><rect x="326" y="44" width="8" height="8" fill="{c}"/>'
    s += '<circle cx="196" cy="62" r="3.5"/><circle cx="296" cy="100" r="3.5"/><rect x="196" y="16" width="120" height="44" stroke-dasharray="5 4"/>'
    s += '<rect x="352" y="60" width="64" height="40"/></g>'
    for i, v in enumerate([6, 10, 18, 26, 20, 30, 38, 24, 16, 22, 12, 7]):
        s += f'<rect x="{352+i*7}" y="{128-v}" width="5" height="{v}" fill="{c}" opacity=".38"/>'
    s += f'<text x="300" y="132" font-family="Inter" font-weight="800" font-size="9" fill="{c}" opacity=".6" letter-spacing="2">R G B  ▮▮▮</text></g>'
    return s


def deco_speed(c, w, tx):
    s = ""
    for yy, ln in [(30, 110), (46, 70), (96, 90), (110, 56)]:
        s += f'<line x1="{f(w-150-ln)}" y1="{yy}" x2="{f(w-150)}" y2="{yy}" stroke="{c}" stroke-width="2" stroke-opacity=".5"/>'
    n = max(4, int((w - 132 - tx - 10) // 21))
    for i in range(n):
        op = 1 if i < n * 2 // 3 else .25
        s += f'<polygon points="{tx+i*21},118 {tx+i*21+16},118 {tx+i*21+11},128 {tx+i*21-5},128" fill="{c}" opacity="{op}"/>'
    return s


def deco_chevrons(c, w, fid="logoAccent"):
    s = logo(w - 300, -20, 190, fid, .07)
    for i in range(4):
        s += (f'<polygon points="{w-210+i*14},{BAR_H-30} {w-198+i*14},{BAR_H-30} {w-190+i*14},{BAR_H-18} '
              f'{w-202+i*14},{BAR_H-18}" fill="{c}" opacity="{.25+i*.2}"/>')
    return s


def deco_circuit(c, w):
    s = f'<g stroke="{c}" stroke-width="1.5" fill="none" opacity=".32">'
    s += f'<path d="M{w-380} 20 H{w-260} L{w-240} 40 H{w-160}"/><circle cx="{w-380}" cy="20" r="3" fill="{c}"/>'
    s += f'<path d="M{w-340} 118 H{w-230} L{w-210} 98 H{w-150}"/><circle cx="{w-340}" cy="118" r="3" fill="{c}"/>'
    s += '</g>'
    return s


def deco_hud_target(c, w):
    cx = max(240, w - 250)
    s = f'<g transform="translate({cx}, 70)" stroke="{c}" fill="none" opacity=".38">'
    s += '<circle r="52" stroke-width="1.5" stroke-dasharray="14 8 4 8"/>'
    s += '<circle r="36" stroke-width="1" opacity=".6"/>'
    s += '<circle r="18" stroke-width="2" stroke-dasharray="6 6"/>'
    s += '<line x1="-68" y1="0" x2="-42" y2="0" stroke-width="1.5"/><line x1="42" y1="0" x2="68" y2="0" stroke-width="1.5"/>'
    s += '<line x1="0" y1="-64" x2="0" y2="-42" stroke-width="1.5"/><line x1="0" y1="42" x2="0" y2="64" stroke-width="1.5"/>'
    s += f'<rect x="-95" y="-45" width="32" height="10" fill="{c}" fill-opacity=".2" stroke="none"/>'
    s += f'<text x="-92" y="-37" font-family="Inter" font-weight="800" font-size="7" fill="{c}" stroke="none" letter-spacing="1.5">LOCK // 01</text>'
    s += '</g>'
    return s


def deco_equalizer(c, w):
    sx = max(220, w - 370)
    heights = [22, 48, 34, 68, 86, 52, 74, 96, 62, 40, 78, 56, 30, 64, 44, 24]
    s = f'<g transform="translate({sx}, 0)" opacity=".36">'
    for i, bh in enumerate(heights):
        bx = i * 13
        by = 132 - bh
        s += f'<rect x="{bx}" y="{by}" width="8" height="{bh}" rx="1.5" fill="{c}"/>'
        s += f'<rect x="{bx}" y="{by - 6}" width="8" height="3" fill="#fff" opacity=".8"/>'
    s += '</g>'
    return s


def deco_cyber_grid(c, w):
    sx = max(200, w - 420)
    s = f'<g transform="translate({sx}, 0)" stroke="{c}" fill="none" opacity=".32">'
    for i in range(6):
        y = 18 + i * 21
        s += f'<line x1="0" y1="{y}" x2="270" y2="{y}" stroke-width="1"/>'
    for j in range(8):
        x = j * 38
        s += f'<line x1="{x}" y1="10" x2="{x - 28}" y2="130" stroke-width="1.2"/>'
    s += f'<polygon points="140,22 250,22 232,54 122,54" fill="{c}" fill-opacity=".14" stroke-width="1.5"/>'
    s += f'<text x="144" y="42" font-family="Inter" font-weight="900" font-size="11" fill="{c}" stroke="none" letter-spacing="2">SYS.ACTIVE</text>'
    s += '</g>'
    return s


def deco_radar(c, w):
    cx = max(240, w - 230)
    s = f'<g transform="translate({cx}, 70)" opacity=".38">'
    s += f'<path d="M 0,0 L 58,-28 A 65,65 0 0,1 58,28 Z" fill="{c}" opacity=".35"/>'
    s += f'<circle r="62" fill="none" stroke="{c}" stroke-width="1.5"/>'
    s += f'<circle r="40" fill="none" stroke="{c}" stroke-width="1" stroke-dasharray="4 4"/>'
    s += f'<circle r="18" fill="none" stroke="{c}" stroke-width="1"/>'
    s += f'<circle cx="28" cy="-14" r="3.5" fill="#fff"/><circle cx="-22" cy="24" r="3" fill="{c}"/>'
    s += '</g>'
    return s


def deco_matrix(c, w):
    sx = max(210, w - 390)
    rnd = random.Random(42)
    s = f'<g transform="translate({sx}, 14)" fill="{c}" font-family="Inter" font-weight="800" font-size="10" opacity=".36">'
    for col in range(14):
        for row in range(6):
            if rnd.random() > 0.35:
                ch = rnd.choice(["0", "1", "▪", "▫", "▲", "◆"])
                op = rnd.choice([0.35, 0.65, 1.0])
                s += f'<text x="{col*17}" y="{row*20 + 10}" opacity="{op}">{ch}</text>'
    s += '</g>'
    return s


def deco_slash_bars(c, w):
    sx = max(210, w - 380)
    s = f'<g transform="translate({sx}, 0)" opacity=".34">'
    for i in range(9):
        x = i * 26
        op = 0.25 + (i % 3) * 0.25
        s += f'<polygon points="{x+28},0 {x+44},0 {x+16},140 {x},140" fill="{c}" opacity="{op}"/>'
    s += '</g>'
    return s


def cal_icon(x, y, col, s=1.0):
    return (f'<g transform="translate({f(x)},{f(y)}) scale({s})" fill="none" stroke="{col}" stroke-width="2">'
            f'<rect x="0" y="2" width="20" height="18" rx="2.5"/><line x1="0" y1="8" x2="20" y2="8"/>'
            f'<line x1="5" y1="0" x2="5" y2="4"/><line x1="15" y1="0" x2="15" y2="4"/>'
            f'<rect x="4" y="11" width="3.5" height="3" fill="{col}" stroke="none"/><rect x="9" y="11" width="3.5" height="3" fill="{col}" stroke="none"/>'
            f'<rect x="14" y="11" width="3.5" height="3" fill="{col}" stroke="none"/></g>')


# ----------------------------------------------------------------- bar shapes
def shape_path(name, w, h):
    c = 28
    if name == "pill":
        r = min(h / 2, w / 2)
        return (f"M {f(r)},0 L {f(w-r)},0 A {f(r)},{f(r)} 0 0 1 {f(w-r)},{f(h)} "
                f"L {f(r)},{f(h)} A {f(r)},{f(r)} 0 0 1 {f(r)},0 Z")
    pts = {
        "chamfer":  [(0, 0), (w - c, 0), (w, c), (w, h), (c, h), (0, h - c)],
        "chamfer2": [(c, 0), (w, 0), (w, h - c), (w - c, h), (0, h), (0, c)],
        "cut4":     [(c, 0), (w - c, 0), (w, c), (w, h - c), (w - c, h), (c, h), (0, h - c), (0, c)],
        "rect":     [(0, 0), (w, 0), (w, h), (0, h)],
        "slant":    [(24, 0), (w, 0), (w - 24, h), (0, h)],
        "arrow":    [(0, 0), (w - 34, 0), (w, h / 2), (w - 34, h), (0, h)],
    }.get(name) or [(0, 0), (w - c, 0), (w, c), (w, h), (c, h), (0, h - c)]
    return "M " + " L ".join(f"{f(x)},{f(y)}" for x, y in pts) + " Z"


def build_bar(uid, x, y, w, ev, th, cfg):
    h = BAR_H
    c = th["main"]
    dpath = shape_path(ev.get("shape", cfg["bar_style"]), w, h)
    skin = ev.get("skin", cfg.get("bar_skin", "cyber_dark"))
    icon = ev.get("icon", "none")
    deco = ev.get("deco", DEFAULT_DECO.get(icon, "none"))
    mode = "wide" if w >= 400 else ("compact" if w >= 200 else "mini")

    g = [f'<g transform="translate({f(x)},{f(y)})">']
    g.append(f'<defs><clipPath id="clip_{uid}"><path d="{dpath}"/></clipPath>')
    if skin == "solid":
        g.append(f'<linearGradient id="body_{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{mix(c,"#000",.15)}"/>'
                 f'<stop offset="1" stop-color="{mix(c,"#000",.45)}"/></linearGradient>')
    elif skin == "glass":
        g.append(f'<linearGradient id="body_{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#111522" stop-opacity=".86"/>'
                 f'<stop offset="1" stop-color="{th["dark2"]}" stop-opacity=".92"/></linearGradient>')
    elif skin == "neon_outline":
        g.append(f'<linearGradient id="body_{uid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#07090F" stop-opacity=".95"/>'
                 f'<stop offset="1" stop-color="#0D121F" stop-opacity=".95"/></linearGradient>')
    else:
        g.append(f'<linearGradient id="body_{uid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#060608"/>'
                 f'<stop offset=".55" stop-color="{th["dark"]}"/><stop offset="1" stop-color="{th["dark2"]}"/></linearGradient>')

    g.append(f'<linearGradient id="panel_{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{th["p1"]}"/>'
             f'<stop offset="1" stop-color="{th["p2"]}"/></linearGradient>')
    if icon == "logo":
        g.append(tint_filter(f"lt_{uid}", ev.get("logo_color") or c))
    if skin == "striped":
        g.append(f'<pattern id="strp_{uid}" width="24" height="24" patternTransform="rotate(45)" patternUnits="userSpaceOnUse">'
                 f'<rect width="12" height="24" fill="{c}" fill-opacity=".09"/></pattern>')
    g.append('</defs>')

    g.append(f'<path d="{dpath}" fill="{c}" opacity="{.75 if skin=="neon_outline" else th["glow"]}" filter="url(#blur6)"/>')
    g.append(f'<path d="{dpath}" transform="translate(0,8)" fill="#000" opacity=".35" filter="url(#blur6)"/>')
    g.append(f'<path d="{dpath}" fill="url(#body_{uid})"/>')
    if skin == "striped":
        g.append(f'<path d="{dpath}" fill="url(#strp_{uid})"/>')

    g.append(f'<g clip-path="url(#clip_{uid})">')
    name, sub = esc(ev["name"]), esc(ev.get("subtitle", ""))
    rng = f'{ev["start"]}' if ev["start"] == ev["end"] else f'{ev["start"]}–{ev["end"]}'
    mon = calendar.month_abbr[cfg["month"]].upper()

    icon_w = 0 if mode == "mini" else (130 if mode == "wide" else (100 if w >= 260 else 84))
    has_icon = icon != "none"
    if has_icon and mode != "mini" and ev.get("icon_panel", True):
        g.append(f'<polygon points="0,0 {icon_w},0 {icon_w-16},{h} 0,{h}" fill="{c}" opacity=".12"/>')
        g.append(f'<line x1="{icon_w-8}" y1="14" x2="{icon_w-8}" y2="{h-14}" stroke="{c}" stroke-opacity=".55" stroke-width="1.5"/>')
    if not has_icon and mode != "mini":
        icon_w = 18

    if skin != "glass":
        g.append(f'<g stroke="{c}" stroke-opacity=".14" stroke-width="1">' +
                 "".join(f'<line x1="{icon_w+10+i*22}" y1="{h}" x2="{icon_w+60+i*22}" y2="0"/>'
                         for i in range(0, 14 if mode == "wide" else 8)) + '</g>')

    tx = icon_w + 18
    if mode == "wide":
        if deco == "editing":
            g.append(deco_editing(c, w))
        elif deco == "speed":
            g.append(deco_speed(c, w, tx))
        elif deco == "chevrons":
            g.append(deco_chevrons(c, w, f"lt_{uid}" if icon == "logo" else "logoAccent"))
        elif deco == "circuit":
            g.append(deco_circuit(c, w))
        elif deco == "hud_target":
            g.append(deco_hud_target(c, w))
        elif deco == "equalizer":
            g.append(deco_equalizer(c, w))
        elif deco == "cyber_grid":
            g.append(deco_cyber_grid(c, w))
        elif deco == "radar":
            g.append(deco_radar(c, w))
        elif deco == "matrix":
            g.append(deco_matrix(c, w))
        elif deco == "slash_bars":
            g.append(deco_slash_bars(c, w))

    if has_icon:
        fn = ICONS.get(icon)
        if icon == "logo":
            inner = logo(-50 * _LOGO_CACHE["ar"], -50, 100, f"lt_{uid}") if _LOGO_CACHE["b64"] else ""
        elif icon == "image":
            inner = icon_image(c, ev)
        elif icon == "svg":
            inner = ev.get("icon_svg", "")
        elif fn:
            inner = fn(c)
        else:
            inner = ""
        if mode == "mini":
            g.append(f'<g transform="translate({f(w/2)},44) scale(.5)" style="filter:drop-shadow(0 0 5px {c})">{inner}</g>')
        else:
            sc = min(icon_w - 14, 110) / 100
            cx = icon_w / 2 - 4
            g.append(f'<g transform="translate({f(cx)},{h/2+1}) scale({f(sc)})" style="filter:drop-shadow(0 0 6px {c})">{inner}</g>')

    if mode == "wide":
        pw = 132
        maxw = w - pw - tx - 14
        g.append(f'<text x="{tx}" y="64" font-family="Anton" font-style="italic" font-size="29" letter-spacing=".6" fill="#fff" data-maxw="{f(maxw)}">{name}</text>')
        g.append(f'<rect x="{tx}" y="76" width="46" height="3" fill="{c}"/>')
        g.append(f'<text x="{tx}" y="100" font-family="Inter" font-weight="700" font-size="12" letter-spacing="1.3" fill="{c}" data-maxw="{f(maxw)}">{sub}</text>')
        px = w - pw
        g.append(f'<polygon points="{px+18},0 {w},0 {w},{h} {px},{h}" fill="url(#panel_{uid})"/>')
        g.append(f'<polygon points="{px+18},0 {px+10},0 {px-8},{h} {px},{h}" fill="#000" opacity=".25"/>')
        cx = px + (pw + 9) / 2 - 2
        g.append(cal_icon(cx - 10, 20, th["ptxt"], .95))
        fs = 44 if len(rng) <= 4 else 36
        g.append(f'<text x="{f(cx)}" y="86" text-anchor="middle" font-family="Anton" font-style="italic" font-size="{fs}" fill="{th["ptxt"]}" data-maxw="{pw-34}">{rng}</text>')
        g.append(f'<text x="{f(cx)}" y="112" text-anchor="middle" font-family="Inter" font-weight="900" font-size="17" letter-spacing="6" fill="{th["ptxt"]}">{mon}</text>')
    elif mode == "compact":
        maxw = w - tx - 24
        nfs = 23 if w >= 260 else 26
        g.append(f'<text x="{tx}" y="48" font-family="Anton" font-style="italic" font-size="{nfs}" letter-spacing=".4" fill="#fff" data-maxw="{f(maxw)}">{name}</text>')
        g.append(f'<rect x="{tx}" y="57" width="34" height="3" fill="{c}"/>')
        cpl = max(8, int(maxw / (7.4 if w >= 260 else 6.9)))
        lines = []
        for part in ev.get("subtitle", "").split("\n"):
            lines += textwrap.wrap(part, cpl) or [""]
        for i, line in enumerate(lines[:2]):
            fs = 10.5 if w >= 260 else 9.5
            g.append(f'<text x="{tx}" y="{80+i*15}" font-family="Inter" font-weight="700" font-size="{fs}" letter-spacing="{1 if w>=260 else .8}" fill="{c}" data-maxw="{f(maxw)}">{esc(line)}</text>')
        chip_w = 100 if w >= 260 else 104
        g.append(f'<polygon points="{tx},100 {tx+chip_w},100 {tx+chip_w-8},126 {tx},126" fill="url(#panel_{uid})"/>')
        g.append(cal_icon(tx + 8, 106, th["ptxt"], .72))
        g.append(f'<text x="{tx+30}" y="121" font-family="Anton" font-style="italic" font-size="{17.5 if w>=260 else 15.5}" fill="{th["ptxt"]}" data-maxw="{chip_w-34}">{rng} {mon}</text>')
    else:
        g.append(f'<text x="{f(w/2)}" y="92" text-anchor="middle" font-family="Anton" font-style="italic" font-size="16" fill="#fff" data-maxw="{f(w-30)}">{name}</text>')
        g.append(f'<text x="{f(w/2)}" y="119" text-anchor="middle" font-family="Anton" font-style="italic" font-size="16" fill="{c}" data-maxw="{f(w-30)}">{rng} {mon}</text>')

    g.append('</g>')
    sw = "4" if skin == "neon_outline" else "3"
    g.append(f'<path d="{dpath}" fill="none" stroke="{c}" stroke-width="{sw}"/>')
    g.append(f'<path d="{dpath}" fill="none" stroke="#fff" stroke-opacity=".16" stroke-width="1"/>')
    g.append('</g>')
    return "".join(g)


# ----------------------------------------------------------------- modular section builders
def build_background_art(art_style, H, slash_col, accent):
    s = ""
    if art_style == "slashes":
        for pts, op in [
            (f"0,{H*.64:.0f} 560,0 700,0 140,{H} 0,{H}", .08),
            (f"1300,{H} {W},{H*.26:.0f} {W},{H*.41:.0f} 1520,{H}", .07),
            (f"820,{H} 1500,{H*.23:.0f} 1560,{H*.23:.0f} 900,{H}", .045),
        ]:
            s += f'<polygon points="{pts}" fill="{slash_col}" opacity="{op}"/>'
    elif art_style == "rings":
        s += (f'<g fill="none" stroke="{accent}" opacity=".14">'
              f'<circle cx="180" cy="180" r="320" stroke-width="2" stroke-dasharray="14 10"/>'
              f'<circle cx="180" cy="180" r="460" stroke-width="1"/>'
              f'<circle cx="{W-140}" cy="{H-140}" r="380" stroke-width="2" stroke-dasharray="22 12"/>'
              f'<circle cx="{W-140}" cy="{H-140}" r="540" stroke-width="1"/></g>')
    elif art_style == "corner_beams":
        s += (f'<polygon points="0,0 640,0 0,480" fill="{accent}" opacity=".09"/>'
              f'<polygon points="{W},{H} {W-720},{H} {W},{H-520}" fill="{accent}" opacity=".09"/>'
              f'<line x1="0" y1="520" x2="680" y2="0" stroke="{accent}" stroke-width="2" opacity=".22"/>'
              f'<line x1="{W-760}" y1="{H}" x2="{W}" y2="{H-560}" stroke="{accent}" stroke-width="2" opacity=".22"/>')
    elif art_style == "prism":
        s += (f'<polygon points="0,0 {W*.45:.0f},0 {W*.22:.0f},{H} 0,{H}" fill="{slash_col}" opacity=".06"/>'
              f'<polygon points="{W*.55:.0f},0 {W},0 {W},{H} {W*.78:.0f},{H}" fill="{accent}" opacity=".06"/>')
    return s


def build_header_logo(style, ink, accent):
    x0, y0, bw, bh = 60, 52, 210, 244
    cx, cy = x0 + bw / 2, y0 + bh / 2
    ar = _LOGO_CACHE["ar"]
    if style == "box":
        lh = 190
        return (f'<polygon points="60,52 270,52 270,262 236,296 60,296" fill="#0b0b0b"/>'
                f'<polygon points="70,62 260,62 260,258 230,286 70,286" fill="none" stroke="{accent}" stroke-width="1.5" opacity=".6"/>'
                + logo(x0 + (bw - lh * ar) / 2 - 8, y0 + (bh - lh) / 2 - 4, lh, "logoHdr"))
    if style == "circle":
        lh = 162
        return (f'<circle cx="{cx}" cy="{cy}" r="102" fill="#0b0b0b" stroke="{accent}" stroke-width="3.5"/>'
                f'<circle cx="{cx}" cy="{cy}" r="91" fill="none" stroke="{accent}" stroke-width="1.2" stroke-dasharray="10 6" opacity=".65"/>'
                + logo(cx - (lh * ar) / 2, cy - lh / 2, lh, "logoHdr"))
    if style == "hexagon":
        lh = 156
        pts = f"{cx},54 {x0+bw-4},114 {x0+bw-4},234 {cx},294 {x0+4},234 {x0+4},114"
        pts_in = f"{cx},66 {x0+bw-14},120 {x0+bw-14},228 {cx},282 {x0+14},228 {x0+14},120"
        return (f'<polygon points="{pts}" fill="#0b0b0b" stroke="{accent}" stroke-width="3.5"/>'
                f'<polygon points="{pts_in}" fill="none" stroke="{accent}" stroke-width="1.2" opacity=".5"/>'
                + logo(cx - (lh * ar) / 2, cy - lh / 2, lh, "logoHdr"))
    if style == "shield":
        lh = 158
        pts = f"64,56 266,56 266,198 {cx},294 64,198"
        pts_in = f"74,66 256,66 256,192 {cx},280 74,192"
        return (f'<polygon points="{pts}" fill="#0b0b0b" stroke="{accent}" stroke-width="3.5"/>'
                f'<polygon points="{pts_in}" fill="none" stroke="{accent}" stroke-width="1.4" opacity=".55"/>'
                + logo(cx - (lh * ar) / 2, cy - lh / 2 - 8, lh, "logoHdr"))
    if style == "cyber_hud":
        lh = 168
        L = 28
        s = (f'<rect x="64" y="56" width="202" height="236" fill="#0b0b0b" fill-opacity=".82"/>'
             f'<path d="M64 {56+L} V56 H{64+L} M{266-L} 56 H266 V{56+L} M266 {292-L} V292 H{266-L} M{64+L} 292 H64 V{292-L}" '
             f'fill="none" stroke="{accent}" stroke-width="4"/>'
             f'<line x1="64" y1="{cy}" x2="78" y2="{cy}" stroke="{accent}" stroke-width="2"/>'
             f'<line x1="252" y1="{cy}" x2="266" y2="{cy}" stroke="{accent}" stroke-width="2"/>')
        return s + logo(cx - (lh * ar) / 2, cy - lh / 2, lh, "logoHdr")
    if style == "glow_badge":
        lh = 185
        return (f'<circle cx="{cx}" cy="{cy}" r="96" fill="{accent}" opacity=".22" filter="url(#blur6)"/>'
                f'<rect x="68" y="60" width="194" height="228" rx="28" fill="#0b0b0b" fill-opacity=".75" stroke="{accent}" stroke-width="2.5"/>'
                + logo(cx - (lh * ar) / 2, cy - lh / 2, lh, "logoHdr"))
    if style == "outline":
        lh = 172
        pts = "60,52 236,52 270,86 270,296 94,296 60,262"
        s = (f'<defs><clipPath id="hlclip"><polygon points="{pts}"/></clipPath></defs>'
             f'<polygon points="{pts}" fill="#fff" fill-opacity=".08"/>'
             f'<polygon points="{pts}" fill="none" stroke="{ink}" stroke-width="3.5"/>'
             f'<polygon points="72,64 230,64 258,92 258,284 100,284 72,256" fill="none" stroke="{ink}" stroke-width="1.2" opacity=".45"/>'
             f'<polygon points="60,52 100,52 60,92" fill="{ink}"/><polygon points="270,296 230,296 270,256" fill="{ink}"/>')
        return s + logo(x0 + (bw - lh * ar) / 2, y0 + (bh - lh) / 2, lh, "logoHdr")
    lh = 205
    return logo(x0 + (bw - lh * ar) / 2, y0 + (bh - lh) / 2, lh, "logoHdr")


def build_frame(style, H, ink, accent):
    r = W
    s = ""
    if style == "chamfer":
        s += (f'<polygon points="66,22 {r-70},22 {r-22},62 {r-22},{H-62} {r-66},{H-22} 70,{H-22} 22,{H-66} 22,60" fill="none" stroke="{ink}" stroke-width="4"/>'
              f'<polygon points="74,32 {r-76},32 {r-32},70 {r-32},{H-70} {r-72},{H-32} 76,{H-32} 32,{H-72} 32,70" fill="none" stroke="{ink}" stroke-width="1.4" opacity=".45"/>'
              f'<g fill="{ink}"><polygon points="22,60 66,22 150,22 22,126"/><polygon points="{r-22},{H-62} {r-66},{H-22} {r-150},{H-22} {r-22},{H-128}"/></g>')
        for i in range(7):
            x = r - 420 + i * 26
            s += f'<polygon points="{x},22 {x+34},22 {x+22},38 {x-12},38" fill="{ink}"/>'
    elif style == "tech":
        s += (f'<rect x="24" y="24" width="{r-48}" height="{H-48}" fill="none" stroke="{ink}" stroke-width="2" opacity=".6"/>'
              f'<rect x="34" y="34" width="{r-68}" height="{H-68}" fill="none" stroke="{accent}" stroke-width="1.5" stroke-dasharray="18 8 4 8"/>'
              f'<g fill="{accent}"><rect x="20" y="20" width="44" height="8"/><rect x="20" y="20" width="8" height="44"/>'
              f'<rect x="{r-64}" y="{H-28}" width="44" height="8"/><rect x="{r-28}" y="{H-64}" width="8" height="44"/></g>')
    elif style == "double":
        s += (f'<rect x="22" y="22" width="{r-44}" height="{H-44}" fill="none" stroke="{ink}" stroke-width="6"/>'
              f'<rect x="36" y="36" width="{r-72}" height="{H-72}" fill="none" stroke="{ink}" stroke-width="1.6"/>'
              f'<g fill="{ink}"><rect x="16" y="16" width="26" height="26"/><rect x="{r-42}" y="16" width="26" height="26"/>'
              f'<rect x="16" y="{H-42}" width="26" height="26"/><rect x="{r-42}" y="{H-42}" width="26" height="26"/></g>')
    elif style == "corners":
        L, t = 110, 9
        s += f'<rect x="22" y="22" width="{r-44}" height="{H-44}" fill="none" stroke="{ink}" stroke-width="1.5" opacity=".4"/>'
        for (x, y, dx, dy) in [(22, 22, 1, 1), (r - 22, 22, -1, 1), (22, H - 22, 1, -1), (r - 22, H - 22, -1, -1)]:
            s += f'<path d="M{x} {y+dy*L} L{x} {y} L{x+dx*L} {y}" fill="none" stroke="{ink}" stroke-width="{t}" stroke-linecap="square"/>'
    elif style == "rounded":
        s += (f'<rect x="22" y="22" width="{r-44}" height="{H-44}" rx="40" fill="none" stroke="{ink}" stroke-width="5"/>'
              f'<rect x="34" y="34" width="{r-68}" height="{H-68}" rx="30" fill="none" stroke="{ink}" stroke-width="1.5" opacity=".5"/>')
    return s


def build_date_panel(style, year, month, cfg, surf, accent, ink):
    PL = W - 480
    pcx = PL + 210
    s = ""
    txt_col = "#fff"
    if style == "glass":
        s += f'<rect x="{PL}" y="44" width="420" height="248" rx="22" fill="{surf}" fill-opacity=".85" stroke="{accent}" stroke-width="2.5"/>'
    elif style == "pill":
        s += f'<rect x="{PL}" y="44" width="420" height="248" rx="124" fill="{surf}" stroke="{accent}" stroke-width="3"/>'
    elif style == "badge":
        s += (f'<polygon points="{PL},44 {W-60},44 {W-60},252 {pcx},294 {PL},252" fill="{surf}" stroke="{accent}" stroke-width="2.5"/>')
    elif style == "minimal":
        s += f'<line x1="{PL}" y1="54" x2="{PL}" y2="284" stroke="{accent}" stroke-width="5"/>'
        txt_col = ink
    else:  # chamfer
        s += (f'<polygon points="{PL+30},44 {W-80},44 {W-60},64 {W-60},262 {W-90},292 {PL},292 {PL},74" fill="{surf}"/>'
              f'<polygon points="{PL+40},54 {W-86},54 {W-70},70 {W-70},256 {W-96},282 {PL+10},282 {PL+10},80" fill="none" stroke="{accent}" stroke-width="1.5" opacity=".5"/>')

    s += (f'<g font-family="Anton" font-style="italic" text-anchor="middle">'
          f'<text x="{pcx}" y="140" font-size="86" fill="{accent}" letter-spacing="2" data-maxw="380">{calendar.month_name[month].upper()}</text>'
          f'<text x="{pcx+6}" y="200" font-size="54" fill="{accent}" opacity=".65" letter-spacing="22">{year}</text></g>'
          f'<line x1="{PL+30}" y1="222" x2="{W-90}" y2="222" stroke="{accent}" stroke-width="1" opacity=".45"/>'
          f'<text x="{pcx}" y="258" text-anchor="middle" font-family="Inter" font-weight="800" font-size="19" letter-spacing="4" fill="{txt_col}" data-maxw="360">'
          f'{esc(cfg["panel_line"])} <tspan fill="{accent}" font-style="italic">{esc(cfg["panel_line_accent"])}</tspan></text>')
    return s


def build_notice(style, cfg, surf, accent, ink):
    s = ""
    tcol = accent
    if style == "pill":
        s += f'<rect x="60" y="300" width="{W-120}" height="28" rx="14" fill="{surf}" stroke="{accent}" stroke-width="1.5"/>'
    elif style == "tech":
        s += (f'<rect x="60" y="300" width="{W-120}" height="28" fill="{surf}"/>'
              f'<rect x="60" y="300" width="12" height="28" fill="{accent}"/>'
              f'<rect x="{W-72}" y="300" width="12" height="28" fill="{accent}"/>')
    elif style == "outline":
        s += f'<rect x="60" y="300" width="{W-120}" height="28" rx="4" fill="none" stroke="{ink}" stroke-width="2"/>'
        tcol = ink
    elif style == "minimal":
        s += f'<line x1="60" y1="328" x2="{W-60}" y2="328" stroke="{ink}" stroke-width="2" opacity=".4"/>'
        tcol = ink
    else:  # chamfer
        s += f'<polygon points="60,300 {W-88},300 {W-60},328 60,328" fill="{surf}"/>'

    s += (f'<polygon points="78,308 94,314 78,320" fill="{tcol}"/>'
          f'<polygon points="{W-96},308 {W-112},314 {W-96},320" fill="{tcol}"/>'
          f'<text x="108" y="319" font-family="Inter" font-weight="800" font-size="14.5" letter-spacing="3.2" fill="{tcol}" xml:space="preserve" data-maxw="{W-250}">{esc(cfg["notice"])}</text>')
    return s


def build_footer(style, FY, cfg, surf, accent, ink):
    s = ""
    if style == "minimal":
        s += f'<line x1="60" y1="{FY}" x2="{W-60}" y2="{FY}" stroke="{ink}" stroke-width="3"/>'
        lcol, ccol, rcol = ink, ink, accent
    elif style == "floating":
        s += f'<rect x="60" y="{FY}" width="{W-120}" height="84" rx="18" fill="{surf}" stroke="{accent}" stroke-width="2"/>'
        lcol, ccol, rcol = accent, "#fff", accent
    elif style == "bar":
        s += f'<rect x="60" y="{FY}" width="{W-120}" height="84" fill="{surf}"/>'
        lcol, ccol, rcol = accent, "#fff", accent
    elif style == "tech":
        s += (f'<polygon points="60,{FY} {W-60},{FY} {W-60},{FY+84} 60,{FY+84}" fill="{surf}" stroke="{accent}" stroke-width="1.5"/>'
              f'<rect x="60" y="{FY}" width="14" height="84" fill="{accent}"/>'
              f'<rect x="{W-74}" y="{FY}" width="14" height="84" fill="{accent}"/>')
        lcol, ccol, rcol = accent, "#fff", accent
    else:  # chamfer
        s += f'<polygon points="60,{FY} {W-88},{FY} {W-60},{FY+28} {W-60},{FY+84} 88,{FY+84} 60,{FY+56}" fill="{surf}"/>'
        lcol, ccol, rcol = accent, "#fff", accent

    s += logo(84, FY + 12, 60, "logoAccent")
    s += f'<text x="162" y="{FY+54}" font-family="Anton" font-style="italic" font-size="34" letter-spacing="14" fill="{lcol}" data-maxw="620">{esc(cfg["footer_left"])}</text>'
    s += f'<text x="{W/2}" y="{FY+49}" text-anchor="middle" font-family="Inter" font-weight="700" font-size="14" letter-spacing="3.2" fill="{ccol}" opacity=".85" data-maxw="760">{esc(cfg["footer_center"])}</text>'
    s += f'<text x="{W-96}" y="{FY+54}" text-anchor="end" font-family="Anton" font-style="italic" font-size="32" letter-spacing="10" fill="{rcol}" data-maxw="520">{esc(cfg["footer_right"])}</text>'
    return s


# ----------------------------------------------------------------- assemble SVG
def build_svg():
    cfg = CONFIG
    ct_name = cfg.get("canvas_theme", "Champ Gold (Classic)")
    ct = CANVAS_THEMES.get(ct_name)

    if ct:
        bg1, bg2, bg3 = ct["bg1"], ct["bg2"], ct["bg3"]
        accent = cfg.get("main_color") or ct["accent"]
        surf = ct["surface"]
        ink = ct["ink"]
        glow_col = ct["glow"]
        vig_col = ct["vig"]
        is_dark = ct["bg_mode"] == "dark"
    else:
        accent = cfg.get("main_color", "#FFCE1B")
        is_dark = lum(accent) < 0.35
        bg1 = mix(accent, "#FFFFFF" if not is_dark else "#1E293B", .25)
        bg2 = accent
        bg3 = mix(accent, "#000000", .15)
        surf = "#0B0B0B" if not is_dark else "#161B28"
        ink = "#0B0B0B" if not is_dark else "#F8FAFC"
        glow_col = mix(accent, "#FFFFFF", .6)
        vig_col = mix(accent, "#000000", .55)

    # Custom background color overrides
    c1_ov = cfg.get("bg_color_1", "auto")
    c2_ov = cfg.get("bg_color_2", "auto")
    if is_hex(c1_ov):
        bg1 = c1_ov
        bg2 = mix(c1_ov, c2_ov if is_hex(c2_ov) else bg3, 0.5)
        is_dark = lum(bg2) < 0.38
        ink = "#F8FAFC" if is_dark else "#0B0B0B"
    if is_hex(c2_ov):
        bg3 = c2_ov
        if not is_hex(c1_ov):
            bg2 = mix(bg1, c2_ov, 0.5)
        is_dark = lum(bg2) < 0.38
        ink = "#F8FAFC" if is_dark else "#0B0B0B"

    hl_style = cfg.get("header_logo_style", "outline")
    hl = cfg.get("header_logo_color", "auto")
    if is_hex(hl):
        hl_col = hl
    else:
        dark_boxes = ("box", "circle", "hexagon", "shield", "cyber_hud", "glow_badge")
        hl_col = accent if (hl_style in dark_boxes or is_dark) else ink

    year, month = cfg["year"], cfg["month"]
    ndays = calendar.monthrange(year, month)[1]
    DW = BODY_W / ndays
    first_dow = datetime.date(year, month, 1).weekday()
    dow = lambda d: (first_dow + d - 1) % 7
    dx = lambda d: X0 + (d - 1) * DW
    dxe = lambda d: X0 + d * DW
    names = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]

    evs = [dict(e) for e in EVENTS]
    for e in evs:
        if not (1 <= e["start"] <= e["end"] <= ndays):
            raise ValueError(f"Invalid dates for '{e['name']}': {e['start']}-{e['end']} (month has {ndays} days)")

    for e in evs:
        if e.get("row") is not None:
            r = e["row"]
        else:
            r = 0
            while True:
                taken = [o for o in evs if o.get("_row") == r]
                if all(e["end"] < o["start"] or e["start"] > o["end"] for o in taken):
                    break
                r += 1
        e["_row"] = r

    nrows = max(cfg["min_rows"], max((e["_row"] for e in evs), default=0) + 1)
    ROW_Y = [ROW0 + PITCH * i for i in range(nrows)]
    BODY_B = ROW_Y[-1] + BAR_H + 20
    FY = BODY_B + 40
    nat_H = FY + 132

    # Custom output dimensions
    out_w = max(640, int(cfg.get("out_width") or W))
    req_h = int(cfg.get("out_height") or 0)
    if req_h > 0:
        out_h = max(400, req_h)
        # Expand canvas height internally if aspect ratio is taller so nothing gets squished
        target_ratio = out_h / out_w
        eff_H = max(nat_H, int(round(W * target_ratio)))
        if eff_H > nat_H:
            extra = eff_H - nat_H
            BODY_B += extra
            FY += extra
    else:
        eff_H = nat_H
        out_h = int(round(out_w * (eff_H / W)))

    pat = cfg.get("bg_pattern", "dots")
    pat_col = "#FFFFFF" if is_dark else "#000000"
    gdir = cfg.get("bg_gradient_dir", "diag")

    if gdir == "vert":
        grad_tag = f'<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{bg1}"/><stop offset=".5" stop-color="{bg2}"/><stop offset="1" stop-color="{bg3}"/></linearGradient>'
    elif gdir == "horiz":
        grad_tag = f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{bg1}"/><stop offset=".5" stop-color="{bg2}"/><stop offset="1" stop-color="{bg3}"/></linearGradient>'
    elif gdir == "radial":
        grad_tag = f'<radialGradient id="bg" cx=".5" cy=".35" r=".85"><stop offset="0" stop-color="{bg1}"/><stop offset=".55" stop-color="{bg2}"/><stop offset="1" stop-color="{bg3}"/></radialGradient>'
    else:
        grad_tag = f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{bg1}"/><stop offset=".45" stop-color="{bg2}"/><stop offset="1" stop-color="{bg3}"/></linearGradient>'

    o = []
    A = o.append
    A(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{out_w}" height="{out_h}" viewBox="0 0 {W} {eff_H}" preserveAspectRatio="none">
<defs>
  {grad_tag}
  <radialGradient id="glowTL" cx=".12" cy=".05" r=".65"><stop offset="0" stop-color="{glow_col}" stop-opacity=".42"/><stop offset="1" stop-color="{glow_col}" stop-opacity="0"/></radialGradient>
  <radialGradient id="vig" cx=".5" cy=".5" r=".78"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="{vig_col}" stop-opacity=".42"/></radialGradient>
  {tint_filter("logoAccent", accent)}
  {tint_filter("logoHdr", hl_col)}
  {tint_filter("logoWm", pat_col)}
  <filter id="blur6"><feGaussianBlur stdDeviation="6"/></filter>
  <pattern id="pat_dots" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="{pat_col}" opacity=".14"/></pattern>
  <pattern id="pat_grid" width="44" height="44" patternUnits="userSpaceOnUse"><path d="M 44 0 L 0 0 0 44" fill="none" stroke="{pat_col}" stroke-width="1" opacity=".10"/></pattern>
  <pattern id="pat_slashes" width="24" height="24" patternTransform="rotate(45)" patternUnits="userSpaceOnUse"><line x1="0" y1="0" x2="0" y2="24" stroke="{pat_col}" stroke-width="1.5" opacity=".09"/></pattern>
  <pattern id="pat_cross" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M16 11 V21 M11 16 H21" stroke="{pat_col}" stroke-width="1.2" opacity=".12"/></pattern>
  <pattern id="pat_hex" width="56" height="100" patternUnits="userSpaceOnUse"><path d="M28 66L0 50L0 16L28 0L56 16L56 50L28 66L28 100" fill="none" stroke="{pat_col}" stroke-width="1" opacity=".09"/></pattern>
  <pattern id="pat_circuit" width="80" height="80" patternUnits="userSpaceOnUse"><path d="M0 20 H30 L45 35 H80 M20 80 V55 L35 40" fill="none" stroke="{pat_col}" stroke-width="1" opacity=".10"/><circle cx="30" cy="20" r="2" fill="{pat_col}" opacity=".14"/></pattern>
  <pattern id="pat_waves" width="60" height="24" patternUnits="userSpaceOnUse"><path d="M0 12 Q 15 2 30 12 T 60 12" fill="none" stroke="{pat_col}" stroke-width="1.2" opacity=".10"/></pattern>
</defs>''')

    # Background
    A(f'<rect width="{W}" height="{eff_H}" fill="url(#bg)"/><rect width="{W}" height="{eff_H}" fill="url(#glowTL)"/>')
    if pat in ("dots", "grid", "slashes", "cross", "hex", "circuit", "waves"):
        A(f'<rect width="{W}" height="{eff_H}" fill="url(#pat_{pat})"/>')

    slash_col = "#FFFFFF" if not is_dark else accent
    A(build_background_art(cfg.get("bg_art", "slashes"), eff_H, slash_col, accent))

    if cfg["watermark"]:
        A(logo(70, eff_H * .4375, 560, "logoWm", .065))
        A(logo(1560, eff_H * .258, 560, "logoWm", .065))

    A(f'<rect width="{W}" height="{eff_H}" fill="url(#vig)"/>')
    A(build_frame(cfg["frame_style"], eff_H, ink, accent))

    # Header
    hstyle = cfg.get("header_style", "classic")
    A(build_header_logo(hl_style, ink, accent))
    if hstyle == "banner":
        A(f'<rect x="296" y="52" width="1170" height="240" rx="16" fill="{surf}" stroke="{accent}" stroke-width="2"/>')
        t_top, t_main, t_tag = accent, "#FFFFFF", "#CBD5E1"
    elif hstyle == "cyber":
        A(f'<polygon points="296,52 1450,52 1476,78 1476,292 322,292 296,266" fill="{surf}" fill-opacity=".9" stroke="{accent}" stroke-width="2.5"/>')
        t_top, t_main, t_tag = accent, "#FFFFFF", accent
    elif hstyle == "split_line":
        A(f'<line x1="306" y1="142" x2="1450" y2="142" stroke="{accent}" stroke-width="3"/>')
        A(f'<rect x="306" y="138" width="140" height="8" fill="{ink}"/>')
        t_top, t_main, t_tag = (accent if is_dark else ink), ink, ink
    else:
        t_top, t_main, t_tag = (accent if is_dark else ink), ink, ink

    A('<g font-family="Anton" font-style="italic">')
    A(f'<text x="316" y="124" font-size="76" letter-spacing="2" fill="{t_top}" data-maxw="1140">{esc(cfg["top_title"])}</text>')
    A(f'<text x="310" y="248" font-size="128" letter-spacing="1" fill="{t_main}" data-maxw="1150">{esc(cfg["main_title"])}</text></g>')
    tag = "   •   ".join(esc(t) for t in cfg["tagline"])
    A(f'<g font-family="Inter" font-weight="700" font-size="19" fill="{t_tag}" letter-spacing="8"><text x="320" y="282" xml:space="preserve">{tag}</text></g>')

    A(build_date_panel(cfg.get("date_panel_style", "chamfer"), year, month, cfg, surf, accent, ink))
    A(build_notice(cfg.get("notice_style", "chamfer"), cfg, surf, accent, ink))

    # Day header + grid
    gstyle = cfg.get("grid_style", "classic")
    A(f'<polygon points="{X0},{DAY_Y} {X0+BODY_W-20},{DAY_Y} {X0+BODY_W},{DAY_Y+20} {X0+BODY_W},{DAY_Y+DAY_H} {X0},{DAY_Y+DAY_H}" fill="{surf}"/>')
    A(f'<rect x="{X0}" y="{DAY_Y+DAY_H}" width="{BODY_W}" height="{BODY_B-DAY_Y-DAY_H}" fill="{pat_col}" opacity=".05"/>')

    for d in range(1, ndays + 1):
        x = dx(d)
        wk = dow(d) in cfg["weekend"]
        if gstyle == "cards":
            A(f'<rect x="{f(x+3)}" y="{DAY_Y+DAY_H+6}" width="{f(DW-6)}" height="{BODY_B-DAY_Y-DAY_H-12}" rx="6" fill="{accent if wk else pat_col}" opacity="{.14 if wk else .06}"/>')
        elif gstyle == "glass_cols":
            if d % 2 == 0 or wk:
                A(f'<rect x="{f(x)}" y="{DAY_Y+DAY_H}" width="{f(DW)}" height="{BODY_B-DAY_Y-DAY_H}" fill="{accent if wk else pat_col}" opacity="{.12 if wk else .04}"/>')
        elif wk:
            A(f'<rect x="{f(x)}" y="{DAY_Y+DAY_H}" width="{f(DW)}" height="{BODY_B-DAY_Y-DAY_H}" fill="{accent if is_dark else "#000"}" opacity=".08"/>')

        if gstyle != "minimal":
            A(f'<line x1="{f(x)}" y1="{DAY_Y+DAY_H}" x2="{f(x)}" y2="{BODY_B}" stroke="{accent if gstyle=="neon" else pat_col}" stroke-opacity="{.28 if gstyle=="neon" else .15}"/>')
        if d > 1:
            A(f'<line x1="{f(x)}" y1="{DAY_Y+8}" x2="{f(x)}" y2="{DAY_Y+DAY_H-8}" stroke="{accent}" stroke-opacity=".25"/>')
        col = accent if wk else "#fff"
        A(f'<text x="{f(x+DW/2)}" y="{DAY_Y+27}" text-anchor="middle" font-family="Inter" font-weight="700" font-size="15" letter-spacing="1.5" fill="{col}" opacity="{1 if wk else .82}">{names[dow(d)]}</text>')
        A(f'<text x="{f(x+DW/2)}" y="{DAY_Y+62}" text-anchor="middle" font-family="Anton" font-size="35" fill="{col}">{d}</text>')

    A(f'<line x1="{X0+BODY_W}" y1="{DAY_Y+DAY_H}" x2="{X0+BODY_W}" y2="{BODY_B}" stroke="{pat_col}" stroke-opacity=".15"/>')
    A(f'<line x1="{X0}" y1="{BODY_B}" x2="{X0+BODY_W}" y2="{BODY_B}" stroke="{accent if gstyle=="neon" else pat_col}" stroke-opacity=".35" stroke-width="2"/>')
    for i in range(nrows - 1):
        y = ROW_Y[i] + BAR_H + 16
        A(f'<line x1="{X0}" y1="{y}" x2="{X0+BODY_W}" y2="{y}" stroke="{pat_col}" stroke-opacity=".12" stroke-dasharray="6 6"/>')

    # Events
    themes = []
    for e in evs:
        ac = icon_color(e, accent) if e.get("auto_color") else None
        if ac:
            themes.append(make_theme(ac))
        elif e.get("color"):
            themes.append(make_theme(e["color"]))
        else:
            tn = e.get("theme", "yellow")
            themes.append(make_theme(EVENT_THEMES.get(tn, tn if tn.startswith("#") else "#FFCE1B")))

    for e, th in zip(evs, themes):
        y = ROW_Y[e["_row"]]
        A(f'<rect x="{f(dx(e["start"]))}" y="{y-10}" width="{f((e["end"]-e["start"]+1)*DW)}" height="{BAR_H+20}" fill="{th["main"]}" opacity=".14"/>')
        lc = th["main"]
        A(f'<g stroke="{lc}" stroke-opacity=".55" stroke-width="1.5"><line x1="{f(dx(e["start"]))}" y1="{y-10}" x2="{f(dx(e["start"]))}" y2="{y+BAR_H+10}"/>'
          f'<line x1="{f(dxe(e["end"]))}" y1="{y-10}" x2="{f(dxe(e["end"]))}" y2="{y+BAR_H+10}"/></g>')

    for i, (e, th) in enumerate(zip(evs, themes)):
        A(build_bar(f"e{i}", dx(e["start"]), ROW_Y[e["_row"]], (e["end"] - e["start"] + 1) * DW, e, th, cfg))

    A(build_footer(cfg.get("footer_style", "chamfer"), FY, cfg, surf, accent, ink))
    A('</svg>')
    return "\n".join(o), out_w, out_h


# ==========================================================================
#                   F A S T   R E N D E R I N G   (Persistent Page)
# ==========================================================================
FIT_JS = """() => {
  const warn = [];
  document.querySelectorAll('text[data-maxw]').forEach(t => {
    const max = parseFloat(t.dataset.maxw), w = t.getBBox().width;
    if (w > max) {
      t.setAttribute('textLength', max);
      t.setAttribute('lengthAdjust', 'spacingAndGlyphs');
      warn.push(t.textContent.trim().slice(0, 26));
    }
  });
  return warn;
}"""

SHELL_HTML = """<!doctype html>
<html><head><meta charset="utf-8">
<style>
@import url("https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@700;800;900&display=swap");
html, body { margin: 0; padding: 0; background: #000; overflow: hidden; }
#root { line-height: 0; }
</style></head>
<body><div id="root"></div></body></html>"""


def prep_svg(svg):
    return (svg.replace('font-family="Anton"', "font-family=\"Anton, Impact, 'Arial Narrow', sans-serif\"")
               .replace('font-family="Inter"', "font-family=\"Inter, 'Segoe UI', Arial, sans-serif\""))


def pick_browser(p):
    last = None
    for ch in ("msedge", "chrome", None):
        try:
            return p.chromium.launch(channel=ch) if ch else p.chromium.launch()
        except Exception as ex:
            last = ex
    raise RuntimeError("No Chrome/Edge or Chromium browser found.\n" + str(last))


class RenderWorker(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.jobs = queue.Queue()
        self.results = queue.Queue()

    def run(self):
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                browser = pick_browser(p)
                cur_w, cur_h, cur_scale = W, 1280, 1
                ctx = browser.new_context(viewport={"width": cur_w, "height": cur_h}, device_scale_factor=cur_scale)
                page = ctx.new_page()
                page.set_content(SHELL_HTML, wait_until="domcontentloaded")
                try:
                    page.evaluate("document.fonts.ready")
                except Exception:
                    pass
                self.results.put(("ready",))

                while True:
                    job = self.jobs.get()
                    if job is None:
                        break
                    while not self.jobs.empty():
                        nxt = self.jobs.get_nowait()
                        if nxt is None:
                            job = None
                            break
                        job = nxt
                    if job is None:
                        break

                    svg, vw, vh, scale, tag = job
                    try:
                        if scale != cur_scale:
                            page.close()
                            ctx.close()
                            ctx = browser.new_context(viewport={"width": vw, "height": vh}, device_scale_factor=scale)
                            page = ctx.new_page()
                            page.set_content(SHELL_HTML, wait_until="domcontentloaded")
                            cur_scale, cur_w, cur_h = scale, vw, vh
                        elif vw != cur_w or vh != cur_h:
                            page.set_viewport_size({"width": vw, "height": vh})
                            cur_w, cur_h = vw, vh

                        clean_svg = prep_svg(svg)
                        squeezed = page.evaluate("""(svgStr) => {
                            document.getElementById('root').innerHTML = svgStr;
                            const warn = [];
                            document.querySelectorAll('text[data-maxw]').forEach(t => {
                                const max = parseFloat(t.dataset.maxw), w = t.getBBox().width;
                                if (w > max) {
                                    t.setAttribute('textLength', max);
                                    t.setAttribute('lengthAdjust', 'spacingAndGlyphs');
                                    warn.push(t.textContent.trim().slice(0, 26));
                                }
                            });
                            return warn;
                        }""", clean_svg)

                        is_preview = (tag == "preview")
                        img_bytes = page.screenshot(
                            type="png" if not is_preview else "jpeg",
                            quality=95 if is_preview else None
                        )
                        self.results.put(("ok", img_bytes, squeezed, tag, vw, vh))
                    except Exception as ex:
                        self.results.put(("err", str(ex), tag))

                browser.close()
        except Exception as ex:
            self.results.put(("fatal", str(ex)))


# ==========================================================================
#                                  C L I
# ==========================================================================
def cli():
    load_logo()
    try:
        svg, ow, oh = build_svg()
    except ValueError as ex:
        sys.exit(f"[x] {ex}")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = pick_browser(p)
        ctx = b.new_context(viewport={"width": ow, "height": oh}, device_scale_factor=CONFIG["scale"])
        pg = ctx.new_page()
        pg.set_content(SHELL_HTML)
        pg.wait_for_timeout(600)
        squeezed = pg.evaluate("(s)=>{document.getElementById('root').innerHTML=s; return (" + FIT_JS + ")();}", prep_svg(svg))
        png = pg.screenshot(type="png")
        b.close()
    if squeezed:
        print("[i] Squeezed:", squeezed)
    out = out_path(CONFIG["output"])
    with open(out, "wb") as fh:
        fh.write(png)
    print(f"✔ Built: {out} ({ow*CONFIG['scale']}x{oh*CONFIG['scale']})")


# ==========================================================================
#                        M O D E R N   D A R K   G U I
# ==========================================================================
def gui():
    import copy
    import tkinter as tk
    from tkinter import ttk, filedialog, colorchooser, messagebox
    try:
        from PIL import Image, ImageTk
    except ImportError:
        sys.exit("Pillow is not installed: pip install pillow")

    CFG_FILE = os.path.join(BASE, "champ_calendar_config.json")
    FRAMES = ["chamfer", "tech", "double", "corners", "rounded", "none"]
    HEADERS = ["classic", "banner", "cyber", "split_line", "minimal"]
    DATE_PANELS = ["chamfer", "glass", "pill", "badge", "minimal"]
    NOTICES = ["chamfer", "pill", "tech", "outline", "minimal"]
    GRIDS = ["classic", "cards", "neon", "glass_cols", "minimal"]
    SHAPES = ["chamfer", "chamfer2", "cut4", "rect", "slant", "arrow", "pill"]
    BAR_SKINS = ["cyber_dark", "glass", "solid", "neon_outline", "striped"]
    FOOTERS = ["chamfer", "floating", "bar", "tech", "minimal"]
    PATTERNS = ["dots", "grid", "hex", "circuit", "waves", "cross", "slashes", "none"]
    BG_ARTS = ["slashes", "rings", "corner_beams", "prism", "none"]
    GRAD_DIRS = ["diag", "vert", "horiz", "radial"]
    LOGO_STYLES = ["outline", "box", "circle", "hexagon", "shield", "cyber_hud", "glow_badge", "none"]
    ICON_LIST = list(ICONS.keys()) + ["image", "svg", "none"]
    DECOS = ["auto", "none", "chevrons", "editing", "speed", "circuit", "hud_target", "equalizer", "cyber_grid", "radar", "matrix", "slash_bars"]
    RES_PRESETS = {
        "Default (1980 × Auto)": (1980, 0),
        "Full HD 16:9 (1920 × 1080)": (1920, 1080),
        "2K QHD (2560 × 1440)": (2560, 1440),
        "4K UHD (3840 × 2160)": (3840, 2160),
        "Ultrawide (2560 × 1080)": (2560, 1080),
        "Square Post (1440 × 1440)": (1440, 1440),
        "Portrait 4:5 (1440 × 1800)": (1440, 1800),
    }
    RES = getattr(getattr(Image, "Resampling", Image), "LANCZOS")

    UI = {
        "bg": "#0F1117",
        "panel": "#161922",
        "card": "#1E222E",
        "input": "#252A38",
        "border": "#2E3548",
        "fg": "#F1F5F9",
        "muted": "#94A3B8",
        "accent": "#FFCE1B",
        "accent_fg": "#0B0B0B",
        "btn": "#282E3F",
        "btn_hover": "#343C52"
    }

    class App:
        def __init__(self, root):
            self.root = root
            self.loading = True
            self.sel = None
            self.pending = 0
            self.dirty = False
            self.after_id = None
            self.pil = None
            self.tkimg = None
            self.worker = RenderWorker()
            self.worker.start()

            root.title("CHAMP STUDIO — Content Calendar Studio Pro")
            root.geometry("1580x920")
            root.minsize(1180, 720)
            root.configure(bg=UI["bg"])
            self.setup_theme()

            # Top Header Bar
            topbar = tk.Frame(root, bg=UI["panel"], height=52)
            topbar.pack(fill="x", side="top")
            topbar.pack_propagate(False)
            tk.Label(topbar, text="⚡ CHAMP STUDIO", font=("Segoe UI", 13, "bold"),
                     bg=UI["panel"], fg=UI["accent"]).pack(side="left", padx=(16, 6))
            tk.Label(topbar, text="CONTENT CALENDAR STUDIO", font=("Segoe UI", 10, "bold"),
                     bg=UI["panel"], fg=UI["muted"]).pack(side="left")

            self.btn(topbar, "💾 Export PNG", self.save_png, accent=True).pack(side="right", padx=(6, 16), pady=9)
            self.btn(topbar, "📂 Load JSON", self.load_config_dialog).pack(side="right", padx=4, pady=9)
            self.btn(topbar, "💾 Save JSON", self.save_config_dialog).pack(side="right", padx=4, pady=9)
            self.btn(topbar, "⟳ Refresh", self.render_preview).pack(side="right", padx=4, pady=9)

            self.auto = tk.BooleanVar(value=True)
            chk = tk.Checkbutton(topbar, text="Live Preview", variable=self.auto,
                                 bg=UI["panel"], fg=UI["fg"], selectcolor=UI["input"],
                                 activebackground=UI["panel"], activeforeground=UI["accent"],
                                 font=("Segoe UI", 9, "bold"))
            chk.pack(side="right", padx=12)

            # Main Split Layout
            main = tk.Frame(root, bg=UI["bg"])
            main.pack(fill="both", expand=True, padx=10, pady=10)

            left = tk.Frame(main, bg=UI["panel"], width=550, highlightbackground=UI["border"], highlightthickness=1)
            left.pack(side="left", fill="y", padx=(0, 10))
            left.pack_propagate(False)

            right = tk.Frame(main, bg=UI["panel"], highlightbackground=UI["border"], highlightthickness=1)
            right.pack(side="left", fill="both", expand=True)

            # Tabs
            nb = ttk.Notebook(left)
            nb.pack(fill="both", expand=True, padx=6, pady=6)

            t_theme = self.scrollable_tab(nb, " 🎨 Theme & Canvas ")
            t_ev = self.scrollable_tab(nb, " 📅 Events ")
            t_txt = self.scrollable_tab(nb, " ✏️ Texts ")
            t_gen = self.scrollable_tab(nb, " ⚙️ Export & Size ")

            self.build_themes_tab(t_theme)
            self.build_events_tab(t_ev)
            self.build_texts_tab(t_txt)
            self.build_general_tab(t_gen)
            self.build_preview(right)

            # Status Bar
            self.status = tk.StringVar(value="Initializing fast render engine…")
            st = tk.Label(root, textvariable=self.status, anchor="w", bg=UI["panel"],
                          fg=UI["muted"], font=("Segoe UI", 9), padx=14, pady=5)
            st.pack(fill="x", side="bottom")

            self.load_config_file(CFG_FILE, silent=True)
            self.cfg_to_widgets()
            self.refresh_tree(select=0 if EVENTS else None)
            self.loading = False
            root.protocol("WM_DELETE_WINDOW", self.on_close)
            root.after(80, self.poll)
            self.schedule(delay=150)

        def setup_theme(self):
            style = ttk.Style()
            try:
                style.theme_use("clam")
            except Exception:
                pass
            style.configure(".", background=UI["panel"], foreground=UI["fg"], font=("Segoe UI", 9))
            style.configure("TFrame", background=UI["panel"])
            style.configure("TLabel", background=UI["panel"], foreground=UI["fg"])
            style.configure("TNotebook", background=UI["panel"], borderwidth=0)
            style.configure("TNotebook.Tab", background=UI["card"], foreground=UI["muted"],
                            padding=[12, 7], font=("Segoe UI", 9, "bold"), borderwidth=0)
            style.map("TNotebook.Tab",
                      background=[("selected", UI["accent"])],
                      foreground=[("selected", UI["accent_fg"])])
            style.configure("TEntry", fieldbackground=UI["input"], foreground=UI["fg"],
                            insertcolor=UI["fg"], bordercolor=UI["border"], padding=5)
            style.configure("TSpinbox", fieldbackground=UI["input"], foreground=UI["fg"],
                            arrowcolor=UI["fg"], bordercolor=UI["border"], padding=4)
            style.configure("TCombobox", fieldbackground=UI["input"], background=UI["btn"],
                            foreground=UI["fg"], arrowcolor=UI["fg"], bordercolor=UI["border"], padding=4)
            style.map("TCombobox", fieldbackground=[("readonly", UI["input"])],
                      foreground=[("readonly", UI["fg"])])
            style.configure("TCheckbutton", background=UI["panel"], foreground=UI["fg"])
            style.map("TCheckbutton", background=[("active", UI["panel"])])
            style.configure("Treeview", background=UI["input"], fieldbackground=UI["input"],
                            foreground=UI["fg"], rowheight=28, bordercolor=UI["border"])
            style.configure("Treeview.Heading", background=UI["card"], foreground=UI["accent"],
                            font=("Segoe UI", 9, "bold"))
            style.map("Treeview", background=[("selected", UI["accent"])],
                      foreground=[("selected", UI["accent_fg"])])

        def btn(self, parent, text, cmd, accent=False, width=None):
            bg = UI["accent"] if accent else UI["btn"]
            fg = UI["accent_fg"] if accent else UI["fg"]
            b = tk.Button(parent, text=text, command=cmd, bg=bg, fg=fg,
                          activebackground=UI["btn_hover"], activeforeground=fg,
                          relief="flat", bd=0, padx=12, pady=5, cursor="hand2",
                          font=("Segoe UI", 9, "bold"))
            if width:
                b.configure(width=width)
            return b

        def scrollable_tab(self, nb, title):
            outer = ttk.Frame(nb)
            nb.add(outer, text=title)
            canvas = tk.Canvas(outer, bg=UI["panel"], highlightthickness=0)
            sb = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
            inner = ttk.Frame(canvas, padding=12)
            inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
            win = canvas.create_window((0, 0), window=inner, anchor="nw")
            canvas.bind("<Configure>", lambda e: canvas.itemconfig(win, width=e.width))
            canvas.configure(yscrollcommand=sb.set)
            canvas.pack(side="left", fill="both", expand=True)
            sb.pack(side="right", fill="y")
            return inner

        def section(self, parent, title):
            lbl = tk.Label(parent, text=title, font=("Segoe UI", 9, "bold"),
                           bg=UI["panel"], fg=UI["accent"], anchor="w")
            lbl.pack(fill="x", pady=(10, 4))
            card = tk.Frame(parent, bg=UI["card"], padx=10, pady=8,
                            highlightbackground=UI["border"], highlightthickness=1)
            card.pack(fill="x", pady=(0, 6))
            return card

        def row(self, parent, r, label, widget):
            tk.Label(parent, text=label, bg=UI["card"], fg=UI["fg"],
                     font=("Segoe UI", 9)).grid(row=r, column=0, sticky="w", padx=(0, 10), pady=4)
            widget.grid(row=r, column=1, sticky="ew", pady=4)
            parent.columnconfigure(1, weight=1)

        def cvar(self, val=""):
            v = tk.StringVar(value=str(val))
            v.trace_add("write", self.on_cfg_var)
            return v

        def evar(self, val=""):
            v = tk.StringVar(value=str(val))
            v.trace_add("write", self.on_event_var)
            return v

        def pick_color(self, var):
            cur = var.get() if is_hex(var.get()) else None
            _, hx = colorchooser.askcolor(color=cur, title="Choose Color")
            if hx:
                var.set(hx.upper())

        def browse(self, var, title="Select File"):
            p = filedialog.askopenfilename(title=title, filetypes=[("Images", "*.png *.jpg *.jpeg *.webp"), ("All", "*.*")])
            if p:
                var.set(p)

        def color_picker_row(self, parent, var, allow_auto=False):
            fr = tk.Frame(parent, bg=UI["card"])
            ttk.Entry(fr, textvariable=var).pack(side="left", fill="x", expand=True)
            if allow_auto:
                self.btn(fr, "Auto", lambda: var.set("auto"), width=4).pack(side="left", padx=(4, 0))
            self.btn(fr, "🎨", lambda: self.pick_color(var), width=3).pack(side="left", padx=(4, 0))
            return fr

        def file_picker_row(self, parent, var):
            fr = tk.Frame(parent, bg=UI["card"])
            ttk.Entry(fr, textvariable=var).pack(side="left", fill="x", expand=True)
            self.btn(fr, "📁", lambda: self.browse(var), width=3).pack(side="left", padx=(4, 0))
            return fr

        # ------------------------------------------------------------ TAB 1: THEMES & CANVAS
        def build_themes_tab(self, p):
            self.v_ctheme = self.cvar()
            self.v_main = self.cvar()
            self.v_bg1 = self.cvar()
            self.v_bg2 = self.cvar()
            self.v_gdir = self.cvar()
            self.v_pat = self.cvar()
            self.v_bgart = self.cvar()

            self.v_frame = self.cvar()
            self.v_hstyle = self.cvar()
            self.v_dpanel = self.cvar()
            self.v_notice = self.cvar()
            self.v_grid = self.cvar()
            self.v_footer = self.cvar()

            self.v_bar = self.cvar()
            self.v_bskin = self.cvar()
            self.v_hls = self.cvar()
            self.v_hlc = self.cvar()
            self.v_wm = tk.BooleanVar(value=True)
            self.v_wm.trace_add("write", self.on_cfg_var)

            c1 = self.section(p, "1. Background & Color Palette")
            cb = ttk.Combobox(c1, textvariable=self.v_ctheme, values=list(CANVAS_THEMES.keys()), state="readonly")
            cb.bind("<<ComboboxSelected>>", self.on_canvas_theme_pick)
            self.row(c1, 0, "Canvas Theme Preset", cb)
            self.row(c1, 1, "Primary Accent Color", self.color_picker_row(c1, self.v_main))
            self.row(c1, 2, "Background Start Color", self.color_picker_row(c1, self.v_bg1, allow_auto=True))
            self.row(c1, 3, "Background End Color", self.color_picker_row(c1, self.v_bg2, allow_auto=True))
            self.row(c1, 4, "Gradient Direction", ttk.Combobox(c1, textvariable=self.v_gdir, values=GRAD_DIRS, state="readonly"))
            self.row(c1, 5, "Background Texture", ttk.Combobox(c1, textvariable=self.v_pat, values=PATTERNS, state="readonly"))
            self.row(c1, 6, "Background Art Layer", ttk.Combobox(c1, textvariable=self.v_bgart, values=BG_ARTS, state="readonly"))

            c2 = self.section(p, "2. Layout & Section Styles")
            self.row(c2, 0, "Outer Border Frame", ttk.Combobox(c2, textvariable=self.v_frame, values=FRAMES, state="readonly"))
            self.row(c2, 1, "Title Header Style", ttk.Combobox(c2, textvariable=self.v_hstyle, values=HEADERS, state="readonly"))
            self.row(c2, 2, "Month / Year Panel", ttk.Combobox(c2, textvariable=self.v_dpanel, values=DATE_PANELS, state="readonly"))
            self.row(c2, 3, "Notice Strip Style", ttk.Combobox(c2, textvariable=self.v_notice, values=NOTICES, state="readonly"))
            self.row(c2, 4, "Calendar Grid Style", ttk.Combobox(c2, textvariable=self.v_grid, values=GRIDS, state="readonly"))
            self.row(c2, 5, "Bottom Footer Style", ttk.Combobox(c2, textvariable=self.v_footer, values=FOOTERS, state="readonly"))

            c3 = self.section(p, "3. Header Logo & Watermark")
            self.row(c3, 0, "Header Logo Frame", ttk.Combobox(c3, textvariable=self.v_hls, values=LOGO_STYLES, state="readonly"))
            self.row(c3, 1, "Header Logo Color", self.color_picker_row(c3, self.v_hlc, allow_auto=True))
            self.row(c3, 2, "Background Watermark", ttk.Checkbutton(c3, text="Show subtle logo watermarks", variable=self.v_wm))

            c4 = self.section(p, "4. Default Event Bar Style")
            self.row(c4, 0, "Default Bar Shape", ttk.Combobox(c4, textvariable=self.v_bar, values=SHAPES, state="readonly"))
            self.row(c4, 1, "Default Bar Skin", ttk.Combobox(c4, textvariable=self.v_bskin, values=BAR_SKINS, state="readonly"))

        def on_canvas_theme_pick(self, *a):
            name = self.v_ctheme.get()
            ct = CANVAS_THEMES.get(name)
            if ct:
                self.v_main.set(ct["accent"])
                self.v_pat.set(ct["pattern"])
                self.v_bgart.set(ct.get("bg_art", "slashes"))
                self.v_bg1.set("auto")
                self.v_bg2.set("auto")

        # ------------------------------------------------------------ TAB 2: EVENTS
        def build_events_tab(self, p):
            top = tk.Frame(p, bg=UI["panel"])
            top.pack(fill="x")
            cols = ("#", "name", "days", "row")
            self.tree = ttk.Treeview(top, columns=cols, show="headings", height=6, selectmode="browse")
            for c, w_ in zip(cols, (34, 250, 85, 55)):
                self.tree.heading(c, text=c.upper())
                self.tree.column(c, width=w_, anchor="w" if c == "name" else "center")
            self.tree.pack(side="left", fill="x", expand=True)
            self.tree.bind("<<TreeviewSelect>>", self.on_select)

            bt = tk.Frame(p, bg=UI["panel"])
            bt.pack(fill="x", pady=6)
            self.btn(bt, "＋ Add", self.ev_add, accent=True).pack(side="left", padx=(0, 4))
            self.btn(bt, "⧉ Duplicate", self.ev_dup).pack(side="left", padx=4)
            self.btn(bt, "✖ Delete", self.ev_del).pack(side="left", padx=4)
            self.btn(bt, "▲", lambda: self.ev_move(-1), width=3).pack(side="right", padx=2)
            self.btn(bt, "▼", lambda: self.ev_move(1), width=3).pack(side="right", padx=2)

            form = self.section(p, "Edit Selected Event")
            self.e_name, self.e_sub = self.evar(), self.evar()
            self.e_start, self.e_end, self.e_row = self.evar(), self.evar(), self.evar()
            self.e_color, self.e_icon = self.evar(), self.evar()
            self.e_img, self.e_svg = self.evar(), self.evar()
            self.e_deco, self.e_shape, self.e_skin = self.evar(), self.evar(), self.evar()
            self.e_logoc = self.evar()
            self.e_auto = tk.BooleanVar(value=False)
            self.e_panel = tk.BooleanVar(value=True)
            self.e_auto.trace_add("write", self.on_event_var)
            self.e_panel.trace_add("write", self.on_event_var)

            r = 0
            self.row(form, r, "Event Title", ttk.Entry(form, textvariable=self.e_name)); r += 1
            self.row(form, r, "Subtitle", ttk.Entry(form, textvariable=self.e_sub)); r += 1

            dates = tk.Frame(form, bg=UI["card"])
            tk.Label(dates, text="From:", bg=UI["card"], fg=UI["muted"]).pack(side="left")
            ttk.Spinbox(dates, from_=1, to=31, textvariable=self.e_start, width=4).pack(side="left", padx=4)
            tk.Label(dates, text="To:", bg=UI["card"], fg=UI["muted"]).pack(side="left")
            ttk.Spinbox(dates, from_=1, to=31, textvariable=self.e_end, width=4).pack(side="left", padx=4)
            tk.Label(dates, text="Row:", bg=UI["card"], fg=UI["muted"]).pack(side="left", padx=(8, 0))
            ttk.Entry(dates, textvariable=self.e_row, width=5).pack(side="left", padx=4)
            self.row(form, r, "Date Range", dates); r += 1

            col = tk.Frame(form, bg=UI["card"])
            ttk.Combobox(col, textvariable=self.e_color, values=list(EVENT_THEMES.keys())).pack(side="left", fill="x", expand=True)
            self.btn(col, "🎨", lambda: self.pick_color(self.e_color), width=3).pack(side="left", padx=(4, 0))
            self.row(form, r, "Theme or #Hex Color", col); r += 1

            self.row(form, r, "Icon", ttk.Combobox(form, textvariable=self.e_icon, values=ICON_LIST, state="readonly")); r += 1
            self.row(form, r, "Custom Icon Image", self.file_picker_row(form, self.e_img)); r += 1
            self.row(form, r, "Bar Shape Override", ttk.Combobox(form, textvariable=self.e_shape, values=["default"] + SHAPES, state="readonly")); r += 1
            self.row(form, r, "Bar Skin Override", ttk.Combobox(form, textvariable=self.e_skin, values=["default"] + BAR_SKINS, state="readonly")); r += 1
            self.row(form, r, "Inner Decoration", ttk.Combobox(form, textvariable=self.e_deco, values=DECOS, state="readonly")); r += 1
            self.row(form, r, "Logo Color (icon=logo)", self.color_picker_row(form, self.e_logoc)); r += 1
            self.row(form, r, "Auto Color Match", ttk.Checkbutton(form, text="Sync bar color with icon image", variable=self.e_auto)); r += 1
            self.row(form, r, "Icon Backing Panel", ttk.Checkbutton(form, text="Show panel & divider behind icon", variable=self.e_panel)); r += 1

        # ------------------------------------------------------------ TAB 3: TEXTS
        def build_texts_tab(self, p):
            c = self.section(p, "Header, Date Panel & Footer Labels")
            self.t_vars = {}
            fields = [
                ("top_title", "Top Header Title"),
                ("main_title", "Main Big Title"),
                ("tagline", "Tagline (comma separated)"),
                ("panel_line", "Date Panel Line (White)"),
                ("panel_line_accent", "Date Panel Line (Accent)"),
                ("notice", "Notice Strip Text"),
                ("footer_left", "Footer Left Text"),
                ("footer_center", "Footer Center Text"),
                ("footer_right", "Footer Right Text"),
            ]
            for i, (k, lab) in enumerate(fields):
                self.t_vars[k] = self.cvar()
                self.row(c, i, lab, ttk.Entry(c, textvariable=self.t_vars[k]))

        # ------------------------------------------------------------ TAB 4: EXPORT & SIZE
        def build_general_tab(self, p):
            c1 = self.section(p, "Output Dimensions & Resolution")
            self.v_preset = tk.StringVar(value="Default (1980 × Auto)")
            self.v_ow = self.cvar()
            self.v_oh = self.cvar()
            self.v_scale = self.cvar()
            self.v_out = self.cvar()

            pcb = ttk.Combobox(c1, textvariable=self.v_preset, values=list(RES_PRESETS.keys()), state="readonly")
            pcb.bind("<<ComboboxSelected>>", self.on_res_preset)
            self.row(c1, 0, "Resolution Preset", pcb)

            dim_fr = tk.Frame(c1, bg=UI["card"])
            tk.Label(dim_fr, text="W:", bg=UI["card"], fg=UI["muted"]).pack(side="left")
            ttk.Spinbox(dim_fr, from_=640, to=7680, increment=10, textvariable=self.v_ow, width=7).pack(side="left", padx=4)
            tk.Label(dim_fr, text="×  H:", bg=UI["card"], fg=UI["muted"]).pack(side="left", padx=(6, 0))
            ttk.Spinbox(dim_fr, from_=0, to=7680, increment=10, textvariable=self.v_oh, width=7).pack(side="left", padx=4)
            tk.Label(dim_fr, text="(0 = Auto)", bg=UI["card"], fg=UI["muted"], font=("Segoe UI", 8)).pack(side="left", padx=4)
            self.row(c1, 1, "Custom Size (px)", dim_fr)

            self.row(c1, 2, "Render Multiplier (Scale)", ttk.Combobox(c1, textvariable=self.v_scale, values=["1", "2", "3"], state="readonly", width=8))
            self.row(c1, 3, "Default Output Filename", ttk.Entry(c1, textvariable=self.v_out))

            c2 = self.section(p, "Calendar Schedule Settings")
            self.v_year, self.v_month = self.cvar(), self.cvar()
            self.v_weekend, self.v_rows = self.cvar(), self.cvar()
            self.v_logo = self.cvar()

            self.row(c2, 0, "Year", ttk.Spinbox(c2, from_=2000, to=2100, textvariable=self.v_year, width=10))
            self.row(c2, 1, "Month (1–12)", ttk.Spinbox(c2, from_=1, to=12, textvariable=self.v_month, width=10))
            self.row(c2, 2, "Weekend Days (0=Mon..6=Sun)", ttk.Entry(c2, textvariable=self.v_weekend))
            self.row(c2, 3, "Minimum Event Rows", ttk.Spinbox(c2, from_=1, to=8, textvariable=self.v_rows, width=10))
            self.row(c2, 4, "Brand Logo File (PNG)", self.file_picker_row(c2, self.v_logo))

        def on_res_preset(self, *a):
            dims = RES_PRESETS.get(self.v_preset.get())
            if dims:
                self.v_ow.set(str(dims[0]))
                self.v_oh.set(str(dims[1]))

        # ------------------------------------------------------------ PREVIEW
        def build_preview(self, p):
            self.pv = tk.Label(p, bg="#090A0F", fg=UI["muted"],
                               text="Preparing fast live preview…", font=("Segoe UI", 11))
            self.pv.pack(fill="both", expand=True, padx=8, pady=8)
            self.pv.bind("<Configure>", lambda e: self.show_preview())

        # ------------------------------------------------------------ SYNC
        def cfg_to_widgets(self):
            was = self.loading
            self.loading = True
            c = CONFIG
            self.v_ctheme.set(c.get("canvas_theme", "Champ Gold (Classic)"))
            self.v_main.set(c.get("main_color", "#FFCE1B"))
            self.v_bg1.set(c.get("bg_color_1", "auto"))
            self.v_bg2.set(c.get("bg_color_2", "auto"))
            self.v_gdir.set(c.get("bg_gradient_dir", "diag"))
            self.v_pat.set(c.get("bg_pattern", "dots"))
            self.v_bgart.set(c.get("bg_art", "slashes"))

            self.v_frame.set(c.get("frame_style", "chamfer"))
            self.v_hstyle.set(c.get("header_style", "classic"))
            self.v_dpanel.set(c.get("date_panel_style", "chamfer"))
            self.v_notice.set(c.get("notice_style", "chamfer"))
            self.v_grid.set(c.get("grid_style", "classic"))
            self.v_bar.set(c.get("bar_style", "chamfer"))
            self.v_bskin.set(c.get("bar_skin", "cyber_dark"))
            self.v_footer.set(c.get("footer_style", "chamfer"))
            self.v_hls.set(c.get("header_logo_style", "outline"))
            self.v_hlc.set(c.get("header_logo_color", "auto"))
            self.v_wm.set(bool(c.get("watermark", True)))

            self.v_ow.set(c.get("out_width", 1980))
            self.v_oh.set(c.get("out_height", 0))
            self.v_year.set(c["year"])
            self.v_month.set(c["month"])
            self.v_scale.set(c["scale"])
            self.v_rows.set(c["min_rows"])
            self.v_logo.set(c["logo_path"])
            self.v_out.set(c["output"])
            self.v_weekend.set(",".join(str(x) for x in c["weekend"]))

            for k, v in self.t_vars.items():
                val = c.get(k, "")
                v.set(", ".join(val) if isinstance(val, (list, tuple)) else val)
            self.loading = was

        def on_cfg_var(self, *a):
            if self.loading:
                return
            c = CONFIG
            def ival(v, lo, hi, old):
                try:
                    return max(lo, min(hi, int(v.get())))
                except ValueError:
                    return old

            c["canvas_theme"] = self.v_ctheme.get()
            mc = self.v_main.get().strip()
            if is_hex(mc):
                c["main_color"] = mc
            b1 = self.v_bg1.get().strip()
            c["bg_color_1"] = b1 if is_hex(b1) else "auto"
            b2 = self.v_bg2.get().strip()
            c["bg_color_2"] = b2 if is_hex(b2) else "auto"
            c["bg_gradient_dir"] = self.v_gdir.get()
            c["bg_pattern"] = self.v_pat.get()
            c["bg_art"] = self.v_bgart.get()

            c["frame_style"] = self.v_frame.get()
            c["header_style"] = self.v_hstyle.get()
            c["date_panel_style"] = self.v_dpanel.get()
            c["notice_style"] = self.v_notice.get()
            c["grid_style"] = self.v_grid.get()
            c["bar_style"] = self.v_bar.get()
            c["bar_skin"] = self.v_bskin.get()
            c["footer_style"] = self.v_footer.get()
            c["header_logo_style"] = self.v_hls.get()
            hc = self.v_hlc.get().strip()
            c["header_logo_color"] = hc if is_hex(hc) else "auto"
            c["watermark"] = bool(self.v_wm.get())

            c["out_width"] = ival(self.v_ow, 640, 7680, c.get("out_width", 1980))
            c["out_height"] = ival(self.v_oh, 0, 7680, c.get("out_height", 0))
            c["year"] = ival(self.v_year, 1970, 2200, c["year"])
            c["month"] = ival(self.v_month, 1, 12, c["month"])
            c["scale"] = ival(self.v_scale, 1, 4, c["scale"])
            c["min_rows"] = ival(self.v_rows, 1, 8, c["min_rows"])
            c["logo_path"] = self.v_logo.get()
            c["output"] = self.v_out.get()
            try:
                c["weekend"] = tuple(int(x) for x in self.v_weekend.get().split(",") if x.strip() != "")
            except ValueError:
                pass

            for k, v in self.t_vars.items():
                if k == "tagline":
                    c[k] = [x.strip() for x in v.get().split(",") if x.strip()]
                else:
                    c[k] = v.get()
            self.schedule()

        # ------------------------------------------------------------ EVENTS CRUD
        def refresh_tree(self, select=None):
            self.tree.delete(*self.tree.get_children())
            for i, e in enumerate(EVENTS):
                rng = f'{e.get("start","?")}–{e.get("end","?")}'
                self.tree.insert("", "end", iid=str(i), values=(i + 1, e.get("name", ""), rng, e.get("row", "auto")))
            if select is not None and EVENTS:
                select = max(0, min(select, len(EVENTS) - 1))
                self.tree.selection_set(str(select))
                self.sel = select
                self.load_event_form()
            else:
                self.sel = None

        def on_select(self, *a):
            sel = self.tree.selection()
            if sel:
                self.sel = int(sel[0])
                self.load_event_form()

        def load_event_form(self):
            if self.sel is None or self.sel >= len(EVENTS):
                return
            e = EVENTS[self.sel]
            was = self.loading
            self.loading = True
            self.e_name.set(e.get("name", ""))
            self.e_sub.set(e.get("subtitle", ""))
            self.e_start.set(e.get("start", 1))
            self.e_end.set(e.get("end", 1))
            self.e_row.set("" if e.get("row") is None else e["row"])
            self.e_color.set(e.get("color") or e.get("theme", "yellow"))
            self.e_icon.set(e.get("icon", "none"))
            self.e_img.set(e.get("icon_image", ""))
            self.e_deco.set(e.get("deco", "auto"))
            self.e_shape.set(e.get("shape", "default"))
            self.e_skin.set(e.get("skin", "default"))
            self.e_auto.set(bool(e.get("auto_color")))
            self.e_panel.set(e.get("icon_panel", True))
            self.e_logoc.set(e.get("logo_color", ""))
            self.loading = was

        def on_event_var(self, *a):
            if self.loading or self.sel is None or self.sel >= len(EVENTS):
                return
            e = EVENTS[self.sel]
            e["name"], e["subtitle"] = self.e_name.get(), self.e_sub.get()
            for key, var in (("start", self.e_start), ("end", self.e_end)):
                try:
                    e[key] = int(var.get())
                except ValueError:
                    pass
            rv = self.e_row.get().strip()
            if rv == "":
                e.pop("row", None)
            else:
                try:
                    e["row"] = max(0, int(rv))
                except ValueError:
                    pass
            cv = self.e_color.get().strip()
            if cv.startswith("#"):
                e["color"] = cv; e.pop("theme", None)
            else:
                e["theme"] = cv or "yellow"; e.pop("color", None)

            e["icon"] = self.e_icon.get() or "none"
            if self.e_img.get():
                e["icon_image"] = self.e_img.get()
            else:
                e.pop("icon_image", None)

            if self.e_auto.get():
                e["auto_color"] = True
            else:
                e.pop("auto_color", None)

            if self.e_panel.get():
                e.pop("icon_panel", None)
            else:
                e["icon_panel"] = False

            lc = self.e_logoc.get().strip()
            if is_hex(lc):
                e["logo_color"] = lc
            else:
                e.pop("logo_color", None)

            for k, v in (("deco", self.e_deco.get()), ("shape", self.e_shape.get()), ("skin", self.e_skin.get())):
                if v in ("auto", "default", ""):
                    e.pop(k, None)
                else:
                    e[k] = v

            rng = f'{e.get("start","?")}–{e.get("end","?")}'
            self.tree.item(str(self.sel), values=(self.sel + 1, e.get("name", ""), rng, e.get("row", "auto")))
            self.schedule()

        def ev_add(self):
            cols = list(EVENT_THEMES.keys())
            EVENTS.append(dict(name="New Release", subtitle="COMING SOON", start=1, end=5,
                               theme=cols[len(EVENTS) % len(cols)], icon="rocket"))
            self.refresh_tree(select=len(EVENTS) - 1)
            self.schedule(100)

        def ev_dup(self):
            if self.sel is None:
                return
            e = copy.deepcopy(EVENTS[self.sel])
            e["name"] += " Copy"
            e.pop("row", None)
            EVENTS.insert(self.sel + 1, e)
            self.refresh_tree(select=self.sel + 1)
            self.schedule(100)

        def ev_del(self):
            if self.sel is None:
                return
            EVENTS.pop(self.sel)
            self.refresh_tree(select=min(self.sel, len(EVENTS) - 1))
            self.schedule(100)

        def ev_move(self, d):
            i = self.sel
            if i is None or not (0 <= i + d < len(EVENTS)):
                return
            EVENTS[i], EVENTS[i + d] = EVENTS[i + d], EVENTS[i]
            self.refresh_tree(select=i + d)
            self.schedule(100)

        # ------------------------------------------------------------ FAST PREVIEW
        def schedule(self, delay=180):
            if self.loading or not self.auto.get():
                return
            if self.after_id:
                self.root.after_cancel(self.after_id)
            self.after_id = self.root.after(delay, self.render_preview)

        def render_preview(self):
            self.after_id = None
            if self.pending > 0:
                self.dirty = True
                return
            try:
                del WARNINGS[:]
                load_logo()
                svg, ow, oh = build_svg()
            except ValueError as ex:
                self.status.set(f"⚠ {ex}")
                return
            self.pending += 1
            self.status.set("⚡ Updating preview…")
            self.worker.jobs.put((svg, ow, oh, 1, "preview"))

        def save_png(self):
            name = os.path.basename(CONFIG["output"]) or "calendar.png"
            path = filedialog.asksaveasfilename(defaultextension=".png", initialfile=name,
                                                filetypes=[("PNG image", "*.png")])
            if not path:
                return
            try:
                del WARNINGS[:]
                load_logo()
                svg, ow, oh = build_svg()
            except ValueError as ex:
                messagebox.showerror("Invalid Configuration", str(ex))
                return
            self.pending += 1
            self.status.set("💾 Exporting high-res PNG…")
            self.worker.jobs.put((svg, ow, oh, CONFIG["scale"], "save:" + path))

        def poll(self):
            try:
                while True:
                    msg = self.worker.results.get_nowait()
                    kind = msg[0]
                    if kind == "ready":
                        self.status.set("✔ Engine Ready")
                    elif kind == "ok":
                        self.pending = max(0, self.pending - 1)
                        _, img_bytes, squeezed, tag, vw, vh = msg
                        extra = f"  |  ⚠ Text fitted: {', '.join(squeezed)}" if squeezed else ""
                        if tag == "preview":
                            self.pil = Image.open(io.BytesIO(img_bytes)).convert("RGB")
                            self.show_preview()
                            sc = CONFIG["scale"]
                            self.status.set(f"✔ Preview synced  •  Output: {vw*sc} × {vh*sc} px" + extra)
                        else:
                            path = tag[5:]
                            with open(path, "wb") as fh:
                                fh.write(img_bytes)
                            self.status.set(f"✔ Saved: {path}" + extra)
                            messagebox.showinfo("Export Complete", f"Saved successfully:\n{path}")
                        if self.dirty and self.pending == 0:
                            self.dirty = False
                            self.render_preview()
                    elif kind == "err":
                        self.pending = max(0, self.pending - 1)
                        self.status.set("Render error: " + msg[1][:180])
                    elif kind == "fatal":
                        self.pending = 0
                        messagebox.showerror("Browser Error", msg[1])
            except queue.Empty:
                pass
            self.root.after(60, self.poll)

        def show_preview(self):
            if self.pil is None:
                return
            w, h = self.pv.winfo_width() - 12, self.pv.winfo_height() - 12
            if w < 50 or h < 50:
                return
            iw, ih = self.pil.size
            s = min(w / iw, h / ih)
            im = self.pil.resize((max(1, int(iw * s)), max(1, int(ih * s))), RES)
            self.tkimg = ImageTk.PhotoImage(im)
            self.pv.configure(image=self.tkimg, text="")

        # ------------------------------------------------------------ FILES
        def load_config_file(self, path, silent=False):
            if not os.path.exists(path):
                return False
            try:
                data = json.load(open(path, encoding="utf-8"))
                CONFIG.update(data.get("CONFIG", {}))
                CONFIG["weekend"] = tuple(CONFIG.get("weekend", (5, 6)))
                if "EVENTS" in data:
                    EVENTS[:] = data["EVENTS"]
                return True
            except Exception as ex:
                if not silent:
                    messagebox.showerror("Load Failed", str(ex))
                return False

        def save_config_file(self, path):
            json.dump({"CONFIG": CONFIG, "EVENTS": EVENTS}, open(path, "w", encoding="utf-8"),
                      ensure_ascii=False, indent=2)

        def load_config_dialog(self):
            p = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
            if p and self.load_config_file(p):
                self.cfg_to_widgets()
                self.refresh_tree(select=0 if EVENTS else None)
                self.schedule(100)

        def save_config_dialog(self):
            p = filedialog.asksaveasfilename(defaultextension=".json", initialfile="calendar_config.json",
                                             filetypes=[("JSON", "*.json")])
            if p:
                self.save_config_file(p)
                self.status.set(f"✔ Config saved: {p}")

        def on_close(self):
            try:
                self.save_config_file(CFG_FILE)
            except Exception:
                pass
            self.worker.jobs.put(None)
            self.root.destroy()

    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    if "--cli" in sys.argv:
        cli()
    else:
        gui()