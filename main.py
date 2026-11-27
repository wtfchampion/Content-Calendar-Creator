"""
==========================================================================
 CHAMP STUDIO  -  CONTENT CALENDAR BUILDER   (GUI + CLI)
==========================================================================
 اجرای برنامه با رابط گرافیکی:        python champ_calendar_gui.py
 اجرای بدون GUI (از روی CONFIG/EVENTS): python champ_calendar_gui.py --cli

 نصب (یک بار):
        pip install playwright pillow
 مرورگر: برنامه اول Microsoft Edge / Chrome نصب‌شده‌ی خودت رو استفاده می‌کنه.
 اگه هیچ‌کدوم نبود:   python -m playwright install chromium

 فونت‌ها: Anton و Inter (اگه اینترنت باشه خودکار لود می‌شن؛ وگرنه فونت
 جایگزین استفاده می‌شه).  تنظیمات آخرین بار خودکار توی
 champ_calendar_config.json کنار برنامه ذخیره می‌شه.
==========================================================================
"""
import base64, calendar, datetime, html, io, math, os, queue, random, sys, textwrap, threading

# ==========================================================================
#                               C O N F I G
# ==========================================================================
CONFIG = dict(
    output="Champ_Studio_Content_Calendar.png",   # اسم فایل خروجی
    scale=1,                 # 1 = 1980 px عرض ، 2 = دو برابر (کیفیت بالاتر)
    year=2026,
    month=12,                # 1..12
    logo_path="logo_white_transparent_1024x1024.png",   # لوگوی سفید با پس‌زمینه شفاف
    main_color="#FFCE1B",    # رنگ اصلی (زرد)
    weekend=(5, 6),          # 0=Mon ... 5=Sat, 6=Sun   (روزهایی که زرد می‌شن)

    # ---------------- متن‌ها ----------------
    top_title="CHAMP STUDIO",
    main_title="CONTENT CALENDAR",
    tagline=["PLAN", "CREATE", "DELIVER"],
    panel_line="ONE MONTH.",          # خط پایین پنل تاریخ (سفید)
    panel_line_accent="BIG PLANS.",   # ادامه‌ش (زرد)
    notice=("OFFICIAL CHAMP STUDIO WORK SCHEDULE  //  EVERY EVENT BELOW IS OUR "
            "PLANNED RELEASE & CONTENT WINDOW FOR THE MONTH"),
    footer_left="CHAMP STUDIO",
    footer_center="ALL DATES ARE OUR OFFICIAL WORK SCHEDULE  •  SUBJECT TO CHANGE",
    footer_right="STAY UPDATED!",

    # ---------------- استایل‌ها ----------------
    # بوردر کل عکس:   "chamfer" | "double" | "corners" | "rounded" | "none"
    frame_style="chamfer",
    # شکل پیش‌فرض نوارها:  "chamfer" | "chamfer2" | "cut4" | "rect" | "slant" | "arrow"
    bar_style="chamfer",
    watermark=True,          # لوگوی بزرگ و کم‌رنگ پشت تقویم
    # کادر دور لوگوی بالا-چپ:  "outline" (خط نازک مثل نمونه) | "box" (جعبه‌ی مشکی) | "none" (بدون کادر)
    header_logo_style="outline",
    header_logo_color="auto",   # "auto" یا "#RRGGBB"   (auto = مشکی برای outline/none ، رنگ اصلی برای box)
    min_rows=4,              # حداقل تعداد ردیف (برای ثابت موندن ابعاد 1980x1280)
)

# رنگ‌های آماده. هر اسمی رو می‌تونی توی theme بنویسی یا مستقیم color="#RRGGBB" بدی.
THEMES = {
    "yellow": "#FFCE1B", "green": "#2CFF6B", "cyan": "#18D0FF", "purple": "#B58CFF",
    "red": "#FF2C2C", "orange": "#FF8A1B", "pink": "#FF3DAE", "white": "#FFFFFF",
}

# آیکون‌های آماده:
#   "logo"      لوگوی خودت          "leopard"  پلنگ سبز دیجیتالی
#   "gauge"     سرعت‌سنج            "secret"   علامت ؟ داخل براکت
#   "download"  نشان خاردار دانلود   "bolt" / "star" / "gear"
#   "image"     عکس خودت  -> icon_image="path.png"
#   "svg"       کد SVG خودت (مرکز 0,0 و حدوداً ±50) -> icon_svg="<circle r='30'/>"
#   "none"      بدون آیکون
# دکوراسیون داخل نوار (deco):  "none" | "chevrons" | "editing" | "speed"
#
# هر ایونت:  name, subtitle, start, end  (الزامی)
#            theme یا color, icon, deco, shape, row (اختیاری — row از 0 شروع می‌شه)
#            auto_color=True  -> رنگ بوردر/تم خودکار با رنگ آیکون (لوگو یا عکس) هماهنگ می‌شه
#            logo_color="#hex" -> رنگ لوگوی داخل نوار (icon="logo"); خالی = هم‌رنگ نوار
#            icon_panel=False  -> حذف پنل پشت آیکون و خط جداکننده
#            اگه row ندی، خودکار اولین ردیف خالی انتخاب می‌شه.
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
#                     پایین این خط نیازی به ادیت نیست
# ==========================================================================

esc = html.escape
BASE = os.path.dirname(os.path.abspath(__file__))
WARNINGS = []


def warn(msg):
    WARNINGS.append(msg)
    print(msg)


def resolve(p):
    """مسیر نسبی رو اول از پوشه‌ی فعلی و بعد از پوشه‌ی خود برنامه پیدا می‌کنه."""
    if not p or os.path.isabs(p) or os.path.exists(p):
        return p
    q = os.path.join(BASE, p)
    return q if os.path.exists(q) else p


def out_path(p):
    return p if os.path.isabs(p) else os.path.join(BASE, p)

W = 1980
X0 = 60
BODY_W = W - 2 * X0           # 1860
BAR_H = 140
PITCH = 172
ROW0 = 432
DAY_Y, DAY_H = 346, 74
YEL = CONFIG["main_color"]
ICON_COUNTER = [0]


# ----------------------------------------------------------------- helpers
def hex2rgb(h):
    h = h.lstrip("#")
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
    return dict(main=main, dark=mix(main, "#000000", .90), dark2=mix(main, "#000000", .72),
                p1=mix(main, "#FFFFFF", .45), p2=main,
                ptxt="#0b0b0b" if lum(main) > .42 else "#FFFFFF", glow=.5)


def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


# ----------------------------------------------------------------- colour helpers
def color_matrix(hexc):
    r, g, b = [v / 255 for v in hex2rgb(hexc)]
    return f"0 0 0 0 {r:.3f}  0 0 0 0 {g:.3f}  0 0 0 0 {b:.3f}  0 0 0 1 0"


def tint_filter(fid, hexc):
    return f'<filter id="{fid}" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="{color_matrix(hexc)}"/></filter>'


def dominant_color(path):
    """رنگ غالب (پررنگ‌ترین/رنگی‌ترین) یه عکس رو برمی‌گردونه."""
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
        col = rgb2hex((tot[0] / n, tot[1] / n, tot[2] / n))      # لوگوی سفید/خاکستری
    else:
        return None
    return mix(col, "#FFFFFF", .5) if lum(col) < .28 else col      # رنگ خیلی تیره روی بدنه‌ی تیره دیده نمی‌شه


def icon_color(e):
    ic = e.get("icon")
    if ic == "logo":
        return e.get("logo_color") or YEL
    if ic == "image":
        p = resolve(e.get("icon_image"))
        if p and os.path.exists(p):
            try:
                return dominant_color(p)
            except Exception as ex:                       # noqa
                warn(f"[!] could not read icon colour: {ex}")
    return None


# ----------------------------------------------------------------- logo
LOGO_B64, LOGO_AR = None, 0.687
def load_logo():
    global LOGO_B64, LOGO_AR
    LOGO_B64 = None
    p = resolve(CONFIG["logo_path"])
    if not p or not os.path.exists(p):
        warn(f"[!] Logo not found ({p}) - building without logo")
        return
    try:
        from PIL import Image
        im = Image.open(p).convert("RGBA")
        bb = im.getchannel("A").getbbox()
        if bb:
            im = im.crop(bb)
        LOGO_AR = im.width / im.height
        buf = io.BytesIO(); im.save(buf, "PNG")
        LOGO_B64 = base64.b64encode(buf.getvalue()).decode()
    except ImportError:
        warn("[!] Pillow missing (pip install pillow)")


def logo(x, y, h, filt="logoYellow", op=1):
    if not LOGO_B64:
        return ""
    w = h * LOGO_AR
    return (f'<image href="data:image/png;base64,{LOGO_B64}" x="{f(x)}" y="{f(y)}" width="{f(w)}" '
            f'height="{f(h)}" filter="url(#{filt})" opacity="{op}"/>')


# ----------------------------------------------------------------- icons (all centred on 0,0, about +-50)
def icon_logo(c):
    return logo(-50 * LOGO_AR, -50, 100, "logoYellow") if LOGO_B64 else ""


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


def icon_image(c, ev):
    p = resolve(ev.get("icon_image"))
    if not p or not os.path.exists(p):
        warn(f"[!] icon_image not found: {p}")
        return ""
    from PIL import Image
    im = Image.open(p).convert("RGBA"); ar = im.width / im.height
    w, h = (96, 96 / ar) if ar >= 1 else (96 * ar, 96)
    buf = io.BytesIO(); im.save(buf, "PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f'<image href="data:image/png;base64,{b64}" x="{-w/2:.1f}" y="{-h/2:.1f}" width="{w:.1f}" height="{h:.1f}"/>'


ICONS = {"logo": icon_logo, "leopard": icon_leopard, "gauge": icon_gauge, "secret": icon_secret,
         "download": icon_download, "bolt": icon_bolt, "star": icon_star, "gear": icon_gear}
DEFAULT_DECO = {"logo": "chevrons", "secret": "editing", "download": "speed"}


# ----------------------------------------------------------------- decorations (inside bars)
def deco_editing(c, w):
    s = f'<g transform="translate({max(0, w-540)},0)" opacity=".6"><g fill="none" stroke="{c}" stroke-width="1.4" opacity=".55">'
    s += '<path d="M170 112 C 210 40, 270 130, 330 48" stroke-width="1.8"/><path d="M170 112 L196 62 M330 48 L296 100" stroke-dasharray="3 3"/>'
    s += f'<rect x="166" y="108" width="8" height="8" fill="{c}"/><rect x="326" y="44" width="8" height="8" fill="{c}"/>'
    s += '<circle cx="196" cy="62" r="3.5"/><circle cx="296" cy="100" r="3.5"/><rect x="196" y="16" width="120" height="44" stroke-dasharray="5 4"/>'
    s += '<rect x="352" y="60" width="64" height="40"/>'
    for hx, hy in [(352, 60), (384, 60), (416, 60), (352, 80), (416, 80), (352, 100), (384, 100), (416, 100)]:
        s += f'<rect x="{hx-3}" y="{hy-3}" width="6" height="6" fill="#0b0b0b"/>'
    s += f'<rect x="430" y="14" width="46" height="46"/><path d="M430 60 C 445 54, 458 24, 476 14" stroke-width="1.8"/><circle cx="455" cy="37" r="3" fill="{c}"/>'
    s += '<path d="M430 37 H476 M453 14 V60" opacity=".4" stroke-dasharray="2 3"/>'
    s += '<path d="M352 28 L372 18 L392 28 L372 38 Z"/><path d="M352 36 L372 46 L392 36" opacity=".8"/><path d="M352 43 L372 53 L392 43" opacity=".55"/></g>'
    s += f'<rect x="170" y="14" width="24" height="24" fill="url(#check_{c[1:]})" opacity=".4"/>'
    for i, v in enumerate([6, 10, 18, 26, 20, 30, 38, 24, 16, 22, 12, 7]):
        s += f'<rect x="{352+i*7}" y="{128-v}" width="5" height="{v}" fill="{c}" opacity=".38"/>'
    rnd = random.Random(7)
    for i in range(6):
        for j in range(3):
            if rnd.random() > .35:
                s += f'<rect x="{440+i*6}" y="{92+j*6}" width="5" height="5" fill="{c}" opacity="{rnd.choice([.25,.4,.6])}"/>'
    s += f'<rect x="170" y="124" width="64" height="8" fill="{c}" opacity=".35"/><rect x="240" y="124" width="26" height="8" fill="#fff" opacity=".18"/>'
    s += f'<text x="300" y="132" font-family="Inter" font-weight="800" font-size="9" fill="{c}" opacity=".6" letter-spacing="2">R G B  ▮▮▮</text></g>'
    return s


def deco_speed(c, w, tx):
    s = ""
    for yy, ln in [(30, 110), (46, 70), (96, 90), (110, 56)]:
        s += f'<line x1="{f(w-150-ln)}" y1="{yy}" x2="{f(w-150)}" y2="{yy}" stroke="{c}" stroke-width="2" stroke-opacity=".5"/>'
    n = max(4, int((w - 132 - tx - 10) // 21))
    for i in range(n):
        op = 1 if i < n * 2 // 3 else .25
        s += (f'<polygon points="{tx+i*21},118 {tx+i*21+16},118 {tx+i*21+11},128 {tx+i*21-5},128" fill="{c}" opacity="{op}"/>')
    return s


def deco_chevrons(c, w, fid="logoYellow"):
    s = logo(w - 300, -20, 190, fid, .07)
    for i in range(4):
        s += (f'<polygon points="{w-210+i*14},{BAR_H-30} {w-198+i*14},{BAR_H-30} {w-190+i*14},{BAR_H-18} '
              f'{w-202+i*14},{BAR_H-18}" fill="{c}" opacity="{.25+i*.2}"/>')
    return s


def cal_icon(x, y, col, s=1.0):
    return (f'<g transform="translate({f(x)},{f(y)}) scale({s})" fill="none" stroke="{col}" stroke-width="2">'
            f'<rect x="0" y="2" width="20" height="18" rx="2.5"/><line x1="0" y1="8" x2="20" y2="8"/>'
            f'<line x1="5" y1="0" x2="5" y2="4"/><line x1="15" y1="0" x2="15" y2="4"/>'
            f'<rect x="4" y="11" width="3.5" height="3" fill="{col}" stroke="none"/><rect x="9" y="11" width="3.5" height="3" fill="{col}" stroke="none"/>'
            f'<rect x="14" y="11" width="3.5" height="3" fill="{col}" stroke="none"/></g>')


# ----------------------------------------------------------------- bar shapes (extreme points always touch 0 and w)
def shape_points(name, w, h):
    c = 28
    s = {
        "chamfer":  [(0, 0), (w - c, 0), (w, c), (w, h), (c, h), (0, h - c)],
        "chamfer2": [(c, 0), (w, 0), (w, h - c), (w - c, h), (0, h), (0, c)],
        "cut4":     [(c, 0), (w - c, 0), (w, c), (w, h - c), (w - c, h), (c, h), (0, h - c), (0, c)],
        "rect":     [(0, 0), (w, 0), (w, h), (0, h)],
        "slant":    [(24, 0), (w, 0), (w - 24, h), (0, h)],
        "arrow":    [(0, 0), (w - 34, 0), (w, h / 2), (w - 34, h), (0, h)],
    }.get(name)
    if s is None:
        warn(f"[!] unknown shape '{name}' - using chamfer")
        s = shape_points("chamfer", w, h)
    return s if isinstance(s, str) else " ".join(f"{f(x)},{f(y)}" for x, y in s)


# ----------------------------------------------------------------- one bar
def build_bar(uid, x, y, w, ev, th):
    h = BAR_H
    c = th["main"]
    pts = shape_points(ev.get("shape", CONFIG["bar_style"]), w, h)
    icon = ev.get("icon", "none")
    deco = ev.get("deco", DEFAULT_DECO.get(icon, "none"))
    mode = "wide" if w >= 400 else ("compact" if w >= 200 else "mini")
    g = [f'<g transform="translate({f(x)},{f(y)})">']
    g.append(f'<defs><clipPath id="clip_{uid}"><polygon points="{pts}"/></clipPath>'
             f'<linearGradient id="body_{uid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#050505"/>'
             f'<stop offset=".55" stop-color="{th["dark"]}"/><stop offset="1" stop-color="{th["dark2"]}"/></linearGradient>'
             f'<linearGradient id="panel_{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{th["p1"]}"/>'
             f'<stop offset="1" stop-color="{th["p2"]}"/></linearGradient>'
             + (tint_filter(f"lt_{uid}", ev.get("logo_color") or c) if icon == "logo" else "") + '</defs>')
    g.append(f'<polygon points="{pts}" fill="{c}" opacity="{th["glow"]}" filter="url(#blur6)"/>')
    g.append(f'<polygon points="{pts}" transform="translate(0,8)" fill="#000" opacity=".35" filter="url(#blur6)"/>')
    g.append(f'<polygon points="{pts}" fill="url(#body_{uid})"/>')
    g.append(f'<g clip-path="url(#clip_{uid})">')

    name, sub = esc(ev["name"]), esc(ev.get("subtitle", ""))
    rng = f'{ev["start"]}' if ev["start"] == ev["end"] else f'{ev["start"]}–{ev["end"]}'
    mon = calendar.month_abbr[CONFIG["month"]].upper()

    if mode == "mini":
        icon_w = 0
    else:
        icon_w = 130 if mode == "wide" else (100 if w >= 260 else 84)
    has_icon = icon != "none"
    if has_icon and mode != "mini" and ev.get("icon_panel", True):
        g.append(f'<polygon points="0,0 {icon_w},0 {icon_w-16},{h} 0,{h}" fill="{c}" opacity=".10"/>')
        g.append(f'<line x1="{icon_w-8}" y1="14" x2="{icon_w-8}" y2="{h-14}" stroke="{c}" stroke-opacity=".5" stroke-width="1.5"/>')
    if not has_icon and mode != "mini":
        icon_w = 14
    g.append(f'<g stroke="{c}" stroke-opacity=".16" stroke-width="1">' +
             "".join(f'<line x1="{icon_w+10+i*22}" y1="{h}" x2="{icon_w+60+i*22}" y2="0"/>'
                     for i in range(0, 14 if mode == "wide" else 8)) + '</g>')

    tx = icon_w + 18
    if mode == "wide":
        if deco == "editing":
            g.append(deco_editing(c, w).replace(f"check_{c[1:]}", f"check_{uid}"))
            g.append(f'<defs><pattern id="check_{uid}" width="12" height="12" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="{c}"/><rect x="6" y="6" width="6" height="6" fill="{c}"/></pattern></defs>')
        elif deco == "speed":
            g.append(deco_speed(c, w, tx))
        elif deco == "chevrons":
            g.append(deco_chevrons(c, w, f"lt_{uid}" if icon == "logo" else "logoYellow"))

    # icon
    if has_icon:
        fn = ICONS.get(icon)
        if icon == "logo":
            inner = logo(-50 * LOGO_AR, -50, 100, f"lt_{uid}") if LOGO_B64 else ""
        elif icon == "image":
            inner = icon_image(c, ev)
        elif icon == "svg":
            inner = ev.get("icon_svg", "")
        elif fn:
            inner = fn(c)
        else:
            warn(f"[!] unknown icon '{icon}'"); inner = ""
        if mode == "mini":
            g.append(f'<g transform="translate({f(w/2)},44) scale(.5)" style="filter:drop-shadow(0 0 5px {c})">{inner}</g>')
        else:
            sc = min(icon_w - 14, 110) / 100
            cx = icon_w / 2 - 4
            g.append(f'<g transform="translate({f(cx)},{h/2+1}) scale({f(sc)})" style="filter:drop-shadow(0 0 6px {c})">{inner}</g>')

    # texts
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
        if deco == "speed":
            pass
    else:  # mini
        g.append(f'<text x="{f(w/2)}" y="92" text-anchor="middle" font-family="Anton" font-style="italic" font-size="16" fill="#fff" data-maxw="{f(w-30)}">{name}</text>')
        g.append(f'<text x="{f(w/2)}" y="119" text-anchor="middle" font-family="Anton" font-style="italic" font-size="16" fill="{c}" data-maxw="{f(w-30)}">{rng} {mon}</text>')
    g.append('</g>')
    g.append(f'<polygon points="{pts}" fill="none" stroke="{c}" stroke-width="3"/>')
    g.append(f'<polygon points="{pts}" fill="none" stroke="#fff" stroke-opacity=".12" stroke-width="1"/>')
    g.append('</g>')
    return "".join(g)


# ----------------------------------------------------------------- header logo (frame styles)
def header_logo(style):
    x0, y0, bw, bh = 60, 52, 210, 244        # فضای لوگو
    if style == "box":
        lh = 190
        return ('<polygon points="60,52 270,52 270,262 236,296 60,296" fill="#0b0b0b"/>'
                f'<polygon points="70,62 260,62 260,258 230,286 70,286" fill="none" stroke="{YEL}" stroke-width="1.5" opacity=".55"/>'
                + logo(x0 + (bw - lh * LOGO_AR) / 2 - 8, y0 + (bh - lh) / 2 - 4, lh, "logoHdr"))
    if style == "outline":
        lh = 172
        pts = "60,52 236,52 270,86 270,296 94,296 60,262"
        s = (f'<defs><clipPath id="hlclip"><polygon points="{pts}"/></clipPath></defs>'
             f'<polygon points="{pts}" fill="#fff" fill-opacity=".10"/>'
             '<g clip-path="url(#hlclip)"><polygon points="150,52 215,52 118,296 53,296" fill="#fff" opacity=".20"/>'
             '<polygon points="228,52 244,52 147,296 131,296" fill="#fff" opacity=".12"/></g>'
             f'<polygon points="{pts}" fill="none" stroke="#0b0b0b" stroke-width="3.5"/>'
             '<polygon points="72,64 230,64 258,92 258,284 100,284 72,256" fill="none" stroke="#0b0b0b" stroke-width="1.2" opacity=".45"/>'
             '<polygon points="60,52 100,52 60,92" fill="#0b0b0b"/><polygon points="270,296 230,296 270,256" fill="#0b0b0b"/>'
             '<rect x="262" y="120" width="8" height="46" fill="#0b0b0b" opacity=".85"/>'
             '<rect x="60" y="212" width="8" height="30" fill="#0b0b0b" opacity=".85"/>')
        return s + logo(x0 + (bw - lh * LOGO_AR) / 2, y0 + (bh - lh) / 2, lh, "logoHdr")
    lh = 205                                   # "none": فقط خود لوگو
    return logo(x0 + (bw - lh * LOGO_AR) / 2, y0 + (bh - lh) / 2, lh, "logoHdr")


# ----------------------------------------------------------------- frame (whole-image border)
def build_frame(style, H):
    r = W
    s = ""
    if style == "chamfer":
        s += (f'<polygon points="66,22 {r-70},22 {r-22},62 {r-22},{H-62} {r-66},{H-22} 70,{H-22} 22,{H-66} 22,60" fill="none" stroke="#0b0b0b" stroke-width="4"/>'
              f'<polygon points="74,32 {r-76},32 {r-32},70 {r-32},{H-70} {r-72},{H-32} 76,{H-32} 32,{H-72} 32,70" fill="none" stroke="#0b0b0b" stroke-width="1.4" opacity=".45"/>'
              f'<g fill="#0b0b0b"><polygon points="22,60 66,22 150,22 22,126"/><polygon points="{r-22},{H-62} {r-66},{H-22} {r-150},{H-22} {r-22},{H-128}"/></g>')
        for i in range(7):
            x = r - 420 + i * 26
            s += f'<polygon points="{x},22 {x+34},22 {x+22},38 {x-12},38" fill="#0b0b0b"/>'
        for i in range(7):
            x = 330 + i * 24
            s += f'<polygon points="{x},{H-22} {x+30},{H-22} {x+19},{H-37} {x-11},{H-37}" fill="#0b0b0b"/>'
    elif style == "double":
        s += (f'<rect x="22" y="22" width="{r-44}" height="{H-44}" fill="none" stroke="#0b0b0b" stroke-width="6"/>'
              f'<rect x="36" y="36" width="{r-72}" height="{H-72}" fill="none" stroke="#0b0b0b" stroke-width="1.6"/>'
              f'<g fill="#0b0b0b"><rect x="16" y="16" width="26" height="26"/><rect x="{r-42}" y="16" width="26" height="26"/>'
              f'<rect x="16" y="{H-42}" width="26" height="26"/><rect x="{r-42}" y="{H-42}" width="26" height="26"/></g>')
    elif style == "corners":
        L, t = 110, 9
        s += f'<rect x="22" y="22" width="{r-44}" height="{H-44}" fill="none" stroke="#0b0b0b" stroke-width="1.5" opacity=".5"/>'
        for (x, y, dx, dy) in [(22, 22, 1, 1), (r - 22, 22, -1, 1), (22, H - 22, 1, -1), (r - 22, H - 22, -1, -1)]:
            s += (f'<path d="M{x} {y+dy*L} L{x} {y} L{x+dx*L} {y}" fill="none" stroke="#0b0b0b" stroke-width="{t}" stroke-linecap="square"/>'
                  f'<path d="M{x+dx*18} {y+dy*(L-30)} L{x+dx*18} {y+dy*18} L{x+dx*(L-30)} {y+dy*18}" fill="none" stroke="#0b0b0b" stroke-width="2.5"/>')
    elif style == "rounded":
        s += (f'<rect x="22" y="22" width="{r-44}" height="{H-44}" rx="40" fill="none" stroke="#0b0b0b" stroke-width="5"/>'
              f'<rect x="34" y="34" width="{r-68}" height="{H-68}" rx="30" fill="none" stroke="#0b0b0b" stroke-width="1.5" opacity=".5"/>')
    elif style != "none":
        warn(f"[!] unknown frame_style: {style}")
    return s


# ----------------------------------------------------------------- assemble
def build_svg():
    global YEL
    YEL = CONFIG["main_color"]
    cfg = CONFIG
    hl_style = cfg.get("header_logo_style", "outline")
    hl = cfg.get("header_logo_color", "auto")
    if isinstance(hl, str) and hl.startswith("#") and len(hl) == 7:
        hl_col = hl
    else:
        hl_col = YEL if hl_style == "box" else "#0b0b0b"
    year, month = cfg["year"], cfg["month"]
    ndays = calendar.monthrange(year, month)[1]
    DW = BODY_W / ndays
    first_dow = datetime.date(year, month, 1).weekday()          # 0=Mon
    dow = lambda d: (first_dow + d - 1) % 7
    dx = lambda d: X0 + (d - 1) * DW
    dxe = lambda d: X0 + d * DW
    names = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]

    # ---- validate + place events in rows
    evs = [dict(e) for e in EVENTS]
    for e in evs:
        if not (1 <= e["start"] <= e["end"] <= ndays):
            raise ValueError(f"Invalid dates for «{e['name']}»: {e['start']}-{e['end']} (this month has {ndays} days)")
    rows = []  # list of lists of events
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
        for o in evs:
            if o.get("_row") == r and not (e["end"] < o["start"] or e["start"] > o["end"]):
                warn(f"[!] '{e['name']}' and '{o['name']}' overlap in row {r}")
        e["_row"] = r
    nrows = max(cfg["min_rows"], max(e["_row"] for e in evs) + 1)
    ROW_Y = [ROW0 + PITCH * i for i in range(nrows)]
    BODY_B = ROW_Y[-1] + BAR_H + 20
    FY = BODY_B + 40
    H = FY + 132

    o = []
    A = o.append
    A(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{mix(YEL,'#FFFFFF',.3)}"/><stop offset=".42" stop-color="{YEL}"/><stop offset="1" stop-color="{mix(YEL,'#000000',.06)}"/></linearGradient>
  <radialGradient id="glowTL" cx=".12" cy=".05" r=".6"><stop offset="0" stop-color="#FFF3B0" stop-opacity=".75"/><stop offset="1" stop-color="#FFF3B0" stop-opacity="0"/></radialGradient>
  <radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#7a5500" stop-opacity=".35"/></radialGradient>
  <filter id="logoYellow" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0 0 0 0 {hex2rgb(YEL)[0]/255:.3f}  0 0 0 0 {hex2rgb(YEL)[1]/255:.3f}  0 0 0 0 {hex2rgb(YEL)[2]/255:.3f}  0 0 0 1 0"/></filter>
  {tint_filter("logoHdr", hl_col)}
  <filter id="logoBlack" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0"/></filter>
  <filter id="blur6"><feGaussianBlur stdDeviation="6"/></filter>
  <pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="#000" opacity=".16"/></pattern>
</defs>''')
    # background
    A(f'<rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#glowTL)"/><rect width="{W}" height="{H}" fill="url(#dots)"/>')
    for pts, op in [(f"0,{H*.64:.0f} 560,0 700,0 140,{H} 0,{H}", .10), (f"1300,{H} {W},{H*.26:.0f} {W},{H*.41:.0f} 1520,{H}", .09),
                    (f"820,{H} 1500,{H*.23:.0f} 1560,{H*.23:.0f} 900,{H}", .06)]:
        A(f'<polygon points="{pts}" fill="#fff" opacity="{op}"/>')
    if cfg["watermark"]:
        A(logo(70, H * .4375, 560, "logoBlack", .075))
        A(logo(1560, H * .258, 560, "logoBlack", .075))
        A(logo(-60, H * .70, 420, "logoBlack", .05))
    A(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
    A(build_frame(cfg["frame_style"], H))

    # ---- header
    A(header_logo(hl_style))
    A('<g font-family="Anton" font-style="italic" fill="#0b0b0b">')
    A(f'<text x="312" y="124" font-size="76" letter-spacing="2" data-maxw="1160">{esc(cfg["top_title"])}</text>')
    A(f'<text x="306" y="248" font-size="128" letter-spacing="1" data-maxw="1180">{esc(cfg["main_title"])}</text></g>')
    tag = "   •   ".join(esc(t) for t in cfg["tagline"])
    A(f'<g font-family="Inter" font-weight="700" font-size="19" fill="#0b0b0b" letter-spacing="8"><text x="318" y="282" xml:space="preserve">{tag}</text></g>')
    PL = W - 480
    A(f'<polygon points="{PL+30},44 {W-80},44 {W-60},64 {W-60},262 {W-90},292 {PL},292 {PL},74" fill="#0b0b0b"/>')
    A(f'<polygon points="{PL+40},54 {W-86},54 {W-70},70 {W-70},256 {W-96},282 {PL+10},282 {PL+10},80" fill="none" stroke="{YEL}" stroke-width="1.5" opacity=".5"/>')
    pcx = PL + 210
    A(f'<g font-family="Anton" font-style="italic" text-anchor="middle">'
      f'<text x="{pcx}" y="140" font-size="86" fill="{YEL}" letter-spacing="2" data-maxw="380">{calendar.month_name[month].upper()}</text>'
      f'<text x="{pcx+6}" y="200" font-size="54" fill="{YEL}" opacity=".6" letter-spacing="22">{year}</text></g>')
    A(f'<line x1="{PL+30}" y1="222" x2="{W-90}" y2="222" stroke="{YEL}" stroke-width="1" opacity=".45"/>')
    A(f'<text x="{pcx}" y="258" text-anchor="middle" font-family="Inter" font-weight="800" font-size="19" letter-spacing="4" fill="#fff" data-maxw="360">'
      f'{esc(cfg["panel_line"])} <tspan fill="{YEL}" font-style="italic">{esc(cfg["panel_line_accent"])}</tspan></text>')
    A(f'<polygon points="60,300 {W-88},300 {W-60},328 60,328" fill="#0b0b0b"/>')
    A(f'<polygon points="76,308 92,314 76,320" fill="{YEL}"/><polygon points="{W-96},308 {W-112},314 {W-96},320" fill="{YEL}"/>'
      f'<text x="106" y="319" font-family="Inter" font-weight="800" font-size="14.5" letter-spacing="3.2" fill="{YEL}" xml:space="preserve" data-maxw="{W-250}">{esc(cfg["notice"])}</text>')

    # ---- day header + grid
    A(f'<polygon points="{X0},{DAY_Y} {X0+BODY_W-20},{DAY_Y} {X0+BODY_W},{DAY_Y+20} {X0+BODY_W},{DAY_Y+DAY_H} {X0},{DAY_Y+DAY_H}" fill="#0b0b0b"/>')
    A(f'<rect x="{X0}" y="{DAY_Y+DAY_H}" width="{BODY_W}" height="{BODY_B-DAY_Y-DAY_H}" fill="#fff" opacity=".07"/>')
    for d in range(1, ndays + 1):
        x = dx(d)
        wk = dow(d) in cfg["weekend"]
        if wk:
            A(f'<rect x="{f(x)}" y="{DAY_Y+DAY_H}" width="{f(DW)}" height="{BODY_B-DAY_Y-DAY_H}" fill="#000" opacity=".075"/>')
        A(f'<line x1="{f(x)}" y1="{DAY_Y+DAY_H}" x2="{f(x)}" y2="{BODY_B}" stroke="#000" stroke-opacity=".16"/>')
        if d > 1:
            A(f'<line x1="{f(x)}" y1="{DAY_Y+8}" x2="{f(x)}" y2="{DAY_Y+DAY_H-8}" stroke="{YEL}" stroke-opacity=".22"/>')
        col = YEL if wk else "#fff"
        A(f'<text x="{f(x+DW/2)}" y="{DAY_Y+27}" text-anchor="middle" font-family="Inter" font-weight="700" font-size="15" letter-spacing="1.5" fill="{col}" opacity="{1 if wk else .82}">{names[dow(d)]}</text>')
        A(f'<text x="{f(x+DW/2)}" y="{DAY_Y+62}" text-anchor="middle" font-family="Anton" font-size="35" fill="{col}">{d}</text>')
    A(f'<line x1="{X0+BODY_W}" y1="{DAY_Y+DAY_H}" x2="{X0+BODY_W}" y2="{BODY_B}" stroke="#000" stroke-opacity=".16"/>')
    A(f'<line x1="{X0}" y1="{BODY_B}" x2="{X0+BODY_W}" y2="{BODY_B}" stroke="#000" stroke-opacity=".3" stroke-width="2"/>')
    for i in range(nrows - 1):
        y = ROW_Y[i] + BAR_H + 16
        A(f'<line x1="{X0}" y1="{y}" x2="{X0+BODY_W}" y2="{y}" stroke="#000" stroke-opacity=".12" stroke-dasharray="6 6"/>')

    # ---- events
    themes = []
    for e in evs:
        ac = icon_color(e) if e.get("auto_color") else None
        if ac:
            themes.append(make_theme(ac))
        elif e.get("color"):
            themes.append(make_theme(e["color"]))
        else:
            tn = e.get("theme", "yellow")
            themes.append(make_theme(THEMES.get(tn, tn if tn.startswith("#") else "#FFCE1B")))
    for e, th in zip(evs, themes):
        y = ROW_Y[e["_row"]]
        A(f'<rect x="{f(dx(e["start"]))}" y="{y-10}" width="{f((e["end"]-e["start"]+1)*DW)}" height="{BAR_H+20}" fill="{th["main"]}" opacity=".16"/>')
        lc = "#000" if lum(th["main"]) > .75 and lum(YEL) > .6 else th["main"]
        A(f'<g stroke="{lc}" stroke-opacity=".55" stroke-width="1.5"><line x1="{f(dx(e["start"]))}" y1="{y-10}" x2="{f(dx(e["start"]))}" y2="{y+BAR_H+10}"/>'
          f'<line x1="{f(dxe(e["end"]))}" y1="{y-10}" x2="{f(dxe(e["end"]))}" y2="{y+BAR_H+10}"/></g>')
    for i, (e, th) in enumerate(zip(evs, themes)):
        A(build_bar(f"e{i}", dx(e["start"]), ROW_Y[e["_row"]], (e["end"] - e["start"] + 1) * DW, e, th))

    # ---- footer
    A(f'<polygon points="60,{FY} {W-88},{FY} {W-60},{FY+28} {W-60},{FY+84} 88,{FY+84} 60,{FY+56}" fill="#0b0b0b"/>')
    A(logo(78, FY + 12, 60, "logoYellow"))
    A(f'<text x="156" y="{FY+54}" font-family="Anton" font-style="italic" font-size="34" letter-spacing="14" fill="{YEL}" data-maxw="620">{esc(cfg["footer_left"])}</text>')
    A(f'<text x="{W/2}" y="{FY+49}" text-anchor="middle" font-family="Inter" font-weight="700" font-size="14" letter-spacing="3.2" fill="#fff" opacity=".8" data-maxw="760">{esc(cfg["footer_center"])}</text>')
    A(f'<text x="{W-96}" y="{FY+54}" text-anchor="end" font-family="Anton" font-style="italic" font-size="32" letter-spacing="10" fill="{YEL}" data-maxw="520">{esc(cfg["footer_right"])}</text>')
    A('</svg>')
    return "\n".join(o), H


# ==========================================================================
#                         R E N D E R I N G   (Playwright)
# ==========================================================================
FIT_JS = """() => {
  const warn = [];
  document.querySelectorAll('text[data-maxw]').forEach(t => {
    const max = parseFloat(t.dataset.maxw), w = t.getBBox().width;
    if (w > max) { t.setAttribute('textLength', max); t.setAttribute('lengthAdjust', 'spacingAndGlyphs');
                   warn.push(t.textContent.trim().slice(0, 30)); }
  });
  return warn;
}"""


def page_html(svg):
    # فال‌بک فونت برای وقتی که Anton/Inter نصب نیستن و اینترنت هم نیست
    svg = (svg.replace('font-family="Anton"', "font-family=\"Anton, Impact, 'Arial Narrow', sans-serif\"")
              .replace('font-family="Inter"', "font-family=\"Inter, 'Segoe UI', Arial, sans-serif\""))
    return ('<html><head><style>@import url("https://fonts.googleapis.com/css2?family=Anton&'
            'family=Inter:wght@700;800;900&display=swap"); body{margin:0;background:#000}</style></head>'
            f'<body>{svg}</body></html>')


def pick_browser(p):
    """اول Edge/Chrome نصب‌شده‌ی خود ویندوز، بعد Chromium خود playwright."""
    last = None
    for ch in ("msedge", "chrome", None):
        try:
            return p.chromium.launch(channel=ch) if ch else p.chromium.launch()
        except Exception as ex:          # noqa
            last = ex
    raise RuntimeError(
        "هیچ مرورگری پیدا نشد.\nیکی از این دو کار رو بکن:\n"
        "  1) نصب Microsoft Edge یا Google Chrome\n"
        "  2) توی ترمینال:   python -m playwright install chromium\n\n" + str(last))


def render_svg(browser, svg, H, scale):
    pg = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=scale)
    try:
        pg.set_content(page_html(svg))
        try:
            pg.evaluate("document.fonts.ready")
        except Exception:
            pass
        pg.wait_for_timeout(900)
        squeezed = pg.evaluate(FIT_JS)
        png = pg.screenshot()
    finally:
        pg.close()
    return png, squeezed


class RenderWorker(threading.Thread):
    """یه ترد که مرورگر رو باز نگه می‌داره تا پیش‌نمایش سریع باشه."""
    def __init__(self):
        super().__init__(daemon=True)
        self.jobs, self.results = queue.Queue(), queue.Queue()

    def run(self):
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                browser = pick_browser(p)
                self.results.put(("ready",))
                while True:
                    job = self.jobs.get()
                    if job is None:
                        break
                    svg, H, scale, tag = job
                    try:
                        png, sq = render_svg(browser, svg, H, scale)
                        self.results.put(("ok", png, sq, tag))
                    except Exception as ex:                 # noqa
                        self.results.put(("err", str(ex), tag))
                browser.close()
        except Exception as ex:                             # noqa
            self.results.put(("fatal", str(ex)))


# ==========================================================================
#                                  C L I
# ==========================================================================
def cli():
    load_logo()
    try:
        svg, H = build_svg()
    except ValueError as ex:
        sys.exit(f"[x] {ex}")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = pick_browser(p)
        png, squeezed = render_svg(b, svg, H, CONFIG["scale"])
        b.close()
    if squeezed:
        print("[i] این متن‌ها برای جا شدن فشرده شدن:", squeezed)
    out = out_path(CONFIG["output"])
    with open(out, "wb") as fh:
        fh.write(png)
    open(os.path.splitext(out)[0] + ".svg", "w", encoding="utf-8").write(svg)
    print(f"✔ ساخته شد: {out}  ({W*CONFIG['scale']}x{H*CONFIG['scale']})")


# ==========================================================================
#                                  G U I
# ==========================================================================
def gui():
    import copy, json
    import tkinter as tk
    from tkinter import ttk, filedialog, colorchooser, messagebox
    try:
        from PIL import Image, ImageTk
    except ImportError:
        sys.exit("Pillow نصب نیست:  pip install pillow")

    CFG_FILE = os.path.join(BASE, "champ_calendar_config.json")
    FRAMES = ["chamfer", "double", "corners", "rounded", "none"]
    SHAPES = ["chamfer", "chamfer2", "cut4", "rect", "slant", "arrow"]
    ICON_LIST = list(ICONS.keys()) + ["image", "svg", "none"]
    DECOS = ["auto", "none", "chevrons", "editing", "speed"]
    RES = getattr(getattr(Image, "Resampling", Image), "LANCZOS")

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

            root.title("Champ Studio — Content Calendar Builder")
            root.geometry("1560x900")
            root.minsize(1100, 680)

            paned = ttk.PanedWindow(root, orient="horizontal")
            paned.pack(fill="both", expand=True)
            left = ttk.Frame(paned, width=580)
            right = ttk.Frame(paned)
            paned.add(left, weight=0)
            paned.add(right, weight=1)

            nb = ttk.Notebook(left)
            nb.pack(fill="both", expand=True, padx=6, pady=6)
            t_gen, t_txt, t_ev = ttk.Frame(nb, padding=10), ttk.Frame(nb, padding=10), ttk.Frame(nb, padding=8)
            nb.add(t_gen, text="  General  ")
            nb.add(t_txt, text="  Texts  ")
            nb.add(t_ev, text="  Events  ")

            self.build_general(t_gen)
            self.build_texts(t_txt)
            self.build_events(t_ev)
            self.build_preview(right)

            self.status = tk.StringVar(value="Starting browser…")
            ttk.Label(root, textvariable=self.status, anchor="w", relief="sunken").pack(fill="x", side="bottom")

            self.load_config_file(CFG_FILE, silent=True)
            self.cfg_to_widgets()
            self.refresh_tree(select=0 if EVENTS else None)
            self.loading = False
            root.protocol("WM_DELETE_WINDOW", self.on_close)
            root.after(150, self.poll)
            self.schedule(delay=400)

        # ------------------------------------------------------------ small helpers
        def grid_row(self, parent, r, label, widget, span=1):
            ttk.Label(parent, text=label).grid(row=r, column=0, sticky="w", padx=(0, 8), pady=3)
            widget.grid(row=r, column=1, columnspan=span, sticky="ew", pady=3)
            parent.columnconfigure(1, weight=1)

        def cvar(self, value=""):
            v = tk.StringVar(value=str(value))
            v.trace_add("write", self.on_cfg_var)
            return v

        def evar(self, value=""):
            v = tk.StringVar(value=str(value))
            v.trace_add("write", self.on_event_var)
            return v

        def browse(self, var, title="Select file"):
            p = filedialog.askopenfilename(title=title, filetypes=[("Images", "*.png *.jpg *.jpeg *.webp"), ("All", "*.*")])
            if p:
                var.set(p)

        def pick_color(self, var):
            cur = var.get() if var.get().startswith("#") else None
            _, hx = colorchooser.askcolor(color=cur, title="Pick a color")
            if hx:
                var.set(hx.upper())

        # ------------------------------------------------------------ tabs
        def build_general(self, p):
            self.v_year, self.v_month = self.cvar(), self.cvar()
            self.v_scale, self.v_rows = self.cvar(), self.cvar()
            self.v_logo, self.v_out = self.cvar(), self.cvar()
            self.v_main, self.v_weekend = self.cvar(), self.cvar()
            self.v_frame, self.v_bar = self.cvar(), self.cvar()
            self.v_hls, self.v_hlc = self.cvar(), self.cvar()
            self.v_wm = tk.BooleanVar(value=True)
            self.v_wm.trace_add("write", self.on_cfg_var)

            r = 0
            self.grid_row(p, r, "Year", ttk.Spinbox(p, from_=2000, to=2100, textvariable=self.v_year, width=8)); r += 1
            self.grid_row(p, r, "Month (1-12)", ttk.Spinbox(p, from_=1, to=12, textvariable=self.v_month, width=8)); r += 1
            self.grid_row(p, r, "Main color", self._entry_btn(p, self.v_main, "Pick…", lambda: self.pick_color(self.v_main))); r += 1
            self.grid_row(p, r, "Weekend days (0=Mon … 6=Sun)", ttk.Entry(p, textvariable=self.v_weekend, width=12)); r += 1
            self.grid_row(p, r, "Frame style", ttk.Combobox(p, textvariable=self.v_frame, values=FRAMES, state="readonly")); r += 1
            self.grid_row(p, r, "Default bar shape", ttk.Combobox(p, textvariable=self.v_bar, values=SHAPES, state="readonly")); r += 1
            ttk.Separator(p).grid(row=r, column=0, columnspan=2, sticky="ew", pady=6); r += 1
            self.grid_row(p, r, "Header logo frame", ttk.Combobox(p, textvariable=self.v_hls, values=["outline", "box", "none"], state="readonly")); r += 1
            self.grid_row(p, r, "Header logo color (auto or #hex)", self._entry_btn(p, self.v_hlc, "Pick…", lambda: self.pick_color(self.v_hlc))); r += 1
            self.grid_row(p, r, "Logo file (white PNG)", self._entry_btn(p, self.v_logo, "Browse…", lambda: self.browse(self.v_logo, "Logo"))); r += 1
            self.grid_row(p, r, "Big logo watermark", ttk.Checkbutton(p, variable=self.v_wm)); r += 1
            ttk.Separator(p).grid(row=r, column=0, columnspan=2, sticky="ew", pady=6); r += 1
            self.grid_row(p, r, "Min. rows", ttk.Spinbox(p, from_=1, to=8, textvariable=self.v_rows, width=8)); r += 1
            self.grid_row(p, r, "Export scale", ttk.Combobox(p, textvariable=self.v_scale, values=["1", "2", "3"], state="readonly", width=6)); r += 1
            self.grid_row(p, r, "Default output name", ttk.Entry(p, textvariable=self.v_out)); r += 1

        def _entry_btn(self, parent, var, text, cmd):
            fr = ttk.Frame(parent)
            ttk.Entry(fr, textvariable=var).pack(side="left", fill="x", expand=True)
            ttk.Button(fr, text=text, command=cmd, width=9).pack(side="left", padx=(4, 0))
            return fr

        def build_texts(self, p):
            self.t_vars = {}
            fields = [("top_title", "Top title"), ("main_title", "Main title"), ("tagline", "Tagline (comma separated)"),
                      ("panel_line", "Panel line (white)"), ("panel_line_accent", "Panel line (yellow)"),
                      ("notice", "Notice strip"), ("footer_left", "Footer left"),
                      ("footer_center", "Footer center"), ("footer_right", "Footer right")]
            for i, (k, lab) in enumerate(fields):
                self.t_vars[k] = self.cvar()
                self.grid_row(p, i, lab, ttk.Entry(p, textvariable=self.t_vars[k]))

        def build_events(self, p):
            top = ttk.Frame(p)
            top.pack(fill="x")
            cols = ("#", "name", "days", "row")
            self.tree = ttk.Treeview(top, columns=cols, show="headings", height=7, selectmode="browse")
            for c, w_ in zip(cols, (32, 230, 80, 50)):
                self.tree.heading(c, text=c.upper())
                self.tree.column(c, width=w_, anchor="w" if c == "name" else "center")
            sb = ttk.Scrollbar(top, orient="vertical", command=self.tree.yview)
            self.tree.configure(yscrollcommand=sb.set)
            self.tree.pack(side="left", fill="x", expand=True)
            sb.pack(side="left", fill="y")
            self.tree.bind("<<TreeviewSelect>>", self.on_select)

            bt = ttk.Frame(p)
            bt.pack(fill="x", pady=6)
            for txt, cmd in [("＋ Add", self.ev_add), ("⧉ Duplicate", self.ev_dup), ("✖ Delete", self.ev_del),
                             ("▲", lambda: self.ev_move(-1)), ("▼", lambda: self.ev_move(1))]:
                ttk.Button(bt, text=txt, command=cmd, width=11 if len(txt) > 2 else 4).pack(side="left", padx=2)

            ttk.Separator(p).pack(fill="x", pady=4)
            form = ttk.Frame(p)
            form.pack(fill="both", expand=True)
            self.e_name, self.e_sub = self.evar(), self.evar()
            self.e_start, self.e_end, self.e_row = self.evar(), self.evar(), self.evar()
            self.e_color, self.e_icon = self.evar(), self.evar()
            self.e_img, self.e_svg = self.evar(), self.evar()
            self.e_deco, self.e_shape = self.evar(), self.evar()
            self.e_logoc = self.evar()
            self.e_auto = tk.BooleanVar(value=False)
            self.e_panel = tk.BooleanVar(value=True)
            self.e_auto.trace_add("write", self.on_event_var)
            self.e_panel.trace_add("write", self.on_event_var)

            r = 0
            self.grid_row(form, r, "Name", ttk.Entry(form, textvariable=self.e_name)); r += 1
            self.grid_row(form, r, "Subtitle", ttk.Entry(form, textvariable=self.e_sub)); r += 1
            dates = ttk.Frame(form)
            ttk.Label(dates, text="from").pack(side="left")
            ttk.Spinbox(dates, from_=1, to=31, textvariable=self.e_start, width=5).pack(side="left", padx=4)
            ttk.Label(dates, text="to").pack(side="left")
            ttk.Spinbox(dates, from_=1, to=31, textvariable=self.e_end, width=5).pack(side="left", padx=4)
            ttk.Label(dates, text="   row (empty = auto, 0 = first)").pack(side="left")
            ttk.Entry(dates, textvariable=self.e_row, width=5).pack(side="left", padx=4)
            self.grid_row(form, r, "Days", dates); r += 1
            col = ttk.Frame(form)
            ttk.Combobox(col, textvariable=self.e_color, values=list(THEMES.keys())).pack(side="left", fill="x", expand=True)
            ttk.Button(col, text="Pick…", width=9, command=lambda: self.pick_color(self.e_color)).pack(side="left", padx=(4, 0))
            self.grid_row(form, r, "Color (theme or #hex)", col); r += 1
            self.grid_row(form, r, "Icon", ttk.Combobox(form, textvariable=self.e_icon, values=ICON_LIST, state="readonly")); r += 1
            self.grid_row(form, r, "Icon image (if icon = image)", self._entry_btn(form, self.e_img, "Browse…", lambda: self.browse(self.e_img, "Icon image"))); r += 1
            self.grid_row(form, r, "Icon SVG (if icon = svg)", ttk.Entry(form, textvariable=self.e_svg)); r += 1
            self.grid_row(form, r, "Decoration", ttk.Combobox(form, textvariable=self.e_deco, values=DECOS, state="readonly")); r += 1
            self.grid_row(form, r, "Bar shape", ttk.Combobox(form, textvariable=self.e_shape, values=["default"] + SHAPES, state="readonly")); r += 1
            ttk.Separator(form).grid(row=r, column=0, columnspan=2, sticky="ew", pady=6); r += 1
            self.grid_row(form, r, "Auto color", ttk.Checkbutton(form, variable=self.e_auto,
                          text="Match border color to the icon (logo / image)")); r += 1
            self.grid_row(form, r, "Logo color (icon = logo)", self._entry_btn(form, self.e_logoc, "Pick…", lambda: self.pick_color(self.e_logoc))); r += 1
            self.grid_row(form, r, "Icon panel", ttk.Checkbutton(form, variable=self.e_panel,
                          text="Show panel + divider behind the icon")); r += 1

        def build_preview(self, p):
            bar = ttk.Frame(p)
            bar.pack(fill="x", padx=6, pady=6)
            ttk.Button(bar, text="⟳ Update preview", command=self.render_preview).pack(side="left")
            self.auto = tk.BooleanVar(value=True)
            ttk.Checkbutton(bar, text="Auto preview", variable=self.auto).pack(side="left", padx=10)
            ttk.Button(bar, text="💾 Save PNG…", command=self.save_png).pack(side="left", padx=4)
            ttk.Button(bar, text="Load config…", command=self.load_config_dialog).pack(side="right", padx=4)
            ttk.Button(bar, text="Save config…", command=self.save_config_dialog).pack(side="right", padx=4)
            self.pv = tk.Label(p, bg="#1b1b1b", fg="#bbbbbb", text="Rendering preview…")
            self.pv.pack(fill="both", expand=True, padx=6, pady=(0, 6))
            self.pv.bind("<Configure>", lambda e: self.show_preview())

        # ------------------------------------------------------------ config <-> widgets
        def cfg_to_widgets(self):
            was = self.loading
            self.loading = True
            c = CONFIG
            self.v_year.set(c["year"]); self.v_month.set(c["month"]); self.v_scale.set(c["scale"])
            self.v_rows.set(c["min_rows"]); self.v_logo.set(c["logo_path"]); self.v_out.set(c["output"])
            self.v_main.set(c["main_color"]); self.v_weekend.set(",".join(str(x) for x in c["weekend"]))
            self.v_frame.set(c["frame_style"]); self.v_bar.set(c["bar_style"]); self.v_wm.set(bool(c["watermark"]))
            self.v_hls.set(c.get("header_logo_style", "outline")); self.v_hlc.set(c.get("header_logo_color", "auto"))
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
            c["year"] = ival(self.v_year, 1970, 2200, c["year"])
            c["month"] = ival(self.v_month, 1, 12, c["month"])
            c["scale"] = ival(self.v_scale, 1, 4, c["scale"])
            c["min_rows"] = ival(self.v_rows, 1, 8, c["min_rows"])
            c["logo_path"], c["output"] = self.v_logo.get(), self.v_out.get()
            mc = self.v_main.get().strip()
            if len(mc) == 7 and mc.startswith("#"):
                try:
                    int(mc[1:], 16); c["main_color"] = mc
                except ValueError:
                    pass
            try:
                c["weekend"] = tuple(int(x) for x in self.v_weekend.get().split(",") if x.strip() != "")
            except ValueError:
                pass
            c["frame_style"], c["bar_style"] = self.v_frame.get(), self.v_bar.get()
            c["header_logo_style"] = self.v_hls.get() or "outline"
            hc = self.v_hlc.get().strip()
            c["header_logo_color"] = hc if (hc.startswith("#") and len(hc) == 7) else "auto"
            c["watermark"] = bool(self.v_wm.get())
            for k, v in self.t_vars.items():
                if k == "tagline":
                    c[k] = [x.strip() for x in v.get().split(",") if x.strip()]
                else:
                    c[k] = v.get()
            self.schedule()

        # ------------------------------------------------------------ events list
        def refresh_tree(self, select=None):
            self.tree.delete(*self.tree.get_children())
            for i, e in enumerate(EVENTS):
                self.tree.insert("", "end", iid=str(i), values=self.tree_vals(i, e))
            if select is not None and EVENTS:
                select = max(0, min(select, len(EVENTS) - 1))
                self.tree.selection_set(str(select))
                self.sel = select
                self.load_event_form()
            else:
                self.sel = None

        def tree_vals(self, i, e):
            rng = f'{e.get("start","?")}–{e.get("end","?")}'
            return (i + 1, e.get("name", ""), rng, e["row"] if e.get("row") is not None else "auto")

        def on_select(self, *a):
            sel = self.tree.selection()
            if not sel:
                return
            self.sel = int(sel[0])
            self.load_event_form()

        def load_event_form(self):
            if self.sel is None or self.sel >= len(EVENTS):
                return
            e = EVENTS[self.sel]
            was = self.loading
            self.loading = True
            self.e_name.set(e.get("name", "")); self.e_sub.set(e.get("subtitle", ""))
            self.e_start.set(e.get("start", 1)); self.e_end.set(e.get("end", 1))
            self.e_row.set("" if e.get("row") is None else e["row"])
            self.e_color.set(e.get("color") or e.get("theme", "yellow"))
            self.e_icon.set(e.get("icon", "none"))
            self.e_img.set(e.get("icon_image", "")); self.e_svg.set(e.get("icon_svg", ""))
            self.e_deco.set(e.get("deco", "auto")); self.e_shape.set(e.get("shape", "default"))
            self.e_auto.set(bool(e.get("auto_color"))); self.e_panel.set(e.get("icon_panel", True))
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
            for key, var in (("icon_image", self.e_img), ("icon_svg", self.e_svg)):
                (e.__setitem__(key, var.get()) if var.get() else e.pop(key, None))
            (e.__setitem__("auto_color", True) if self.e_auto.get() else e.pop("auto_color", None))
            (e.pop("icon_panel", None) if self.e_panel.get() else e.__setitem__("icon_panel", False))
            lc = self.e_logoc.get().strip()
            (e.__setitem__("logo_color", lc) if (lc.startswith("#") and len(lc) == 7) else e.pop("logo_color", None))
            d, s = self.e_deco.get(), self.e_shape.get()
            (e.pop("deco", None) if d in ("auto", "") else e.__setitem__("deco", d))
            (e.pop("shape", None) if s in ("default", "") else e.__setitem__("shape", s))
            try:
                self.tree.item(str(self.sel), values=self.tree_vals(self.sel, e))
            except Exception:
                pass
            self.schedule()

        def ev_add(self):
            cols = list(THEMES.keys())
            EVENTS.append(dict(name="New Event", subtitle="SUBTITLE", start=1, end=5,
                               theme=cols[len(EVENTS) % len(cols)], icon="star"))
            self.refresh_tree(select=len(EVENTS) - 1)
            self.schedule()

        def ev_dup(self):
            if self.sel is None:
                return
            e = copy.deepcopy(EVENTS[self.sel]); e["name"] += " copy"; e.pop("row", None)
            EVENTS.insert(self.sel + 1, e)
            self.refresh_tree(select=self.sel + 1)
            self.schedule()

        def ev_del(self):
            if self.sel is None:
                return
            EVENTS.pop(self.sel)
            self.refresh_tree(select=min(self.sel, len(EVENTS) - 1))
            self.schedule()

        def ev_move(self, d):
            i = self.sel
            if i is None or not (0 <= i + d < len(EVENTS)):
                return
            EVENTS[i], EVENTS[i + d] = EVENTS[i + d], EVENTS[i]
            self.refresh_tree(select=i + d)
            self.schedule()

        # ------------------------------------------------------------ rendering
        def schedule(self, delay=900):
            if self.loading or not self.auto.get():
                return
            if self.after_id:
                self.root.after_cancel(self.after_id)
            self.after_id = self.root.after(delay, self.render_preview)

        def make_job(self):
            del WARNINGS[:]
            load_logo()
            return build_svg()

        def render_preview(self):
            self.after_id = None
            if self.pending > 0:
                self.dirty = True
                return
            try:
                svg, H = self.make_job()
            except ValueError as ex:
                self.status.set(f"⚠ {ex}")
                return
            self.pending += 1
            self.status.set("Rendering…")
            self.worker.jobs.put((svg, H, 1, "preview"))

        def save_png(self):
            name = os.path.basename(CONFIG["output"]) or "calendar.png"
            path = filedialog.asksaveasfilename(defaultextension=".png", initialfile=name,
                                                filetypes=[("PNG image", "*.png")])
            if not path:
                return
            try:
                svg, H = self.make_job()
            except ValueError as ex:
                messagebox.showerror("Invalid data", str(ex))
                return
            self.pending += 1
            self.status.set("Exporting…")
            self.worker.jobs.put((svg, H, CONFIG["scale"], "save:" + path))

        def poll(self):
            try:
                while True:
                    msg = self.worker.results.get_nowait()
                    kind = msg[0]
                    if kind == "ready":
                        self.status.set("Ready")
                    elif kind == "ok":
                        self.pending = max(0, self.pending - 1)
                        _, png, squeezed, tag = msg
                        notes = list(WARNINGS)
                        if squeezed:
                            notes.append("squeezed to fit: " + ", ".join(squeezed))
                        extra = ("   ⚠ " + " | ".join(notes)) if notes else ""
                        if tag == "preview":
                            self.pil = Image.open(io.BytesIO(png)).convert("RGB")
                            self.show_preview()
                            self.status.set("Preview updated" + extra)
                        else:
                            path = tag[5:]
                            with open(path, "wb") as fh:
                                fh.write(png)
                            self.status.set(f"Saved: {path}" + extra)
                            messagebox.showinfo("Saved", f"Saved:\n{path}")
                        if self.dirty and self.pending == 0:
                            self.dirty = False
                            self.render_preview()
                    elif kind == "err":
                        self.pending = max(0, self.pending - 1)
                        self.status.set("Render error: " + msg[1][:200])
                    elif kind == "fatal":
                        self.pending = 0
                        self.status.set("Browser error")
                        messagebox.showerror("Browser error", msg[1])
            except queue.Empty:
                pass
            self.root.after(150, self.poll)

        def show_preview(self):
            if self.pil is None:
                return
            w, h = self.pv.winfo_width() - 8, self.pv.winfo_height() - 8
            if w < 50 or h < 50:
                return
            iw, ih = self.pil.size
            s = min(w / iw, h / ih)
            im = self.pil.resize((max(1, int(iw * s)), max(1, int(ih * s))), RES)
            self.tkimg = ImageTk.PhotoImage(im)
            self.pv.configure(image=self.tkimg, text="")

        # ------------------------------------------------------------ config files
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
            except Exception as ex:                                  # noqa
                if not silent:
                    messagebox.showerror("Load failed", str(ex))
                return False

        def save_config_file(self, path):
            json.dump({"CONFIG": CONFIG, "EVENTS": EVENTS}, open(path, "w", encoding="utf-8"),
                      ensure_ascii=False, indent=2)

        def load_config_dialog(self):
            p = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
            if p and self.load_config_file(p):
                self.loading = True
                self.cfg_to_widgets()
                self.loading = False
                self.refresh_tree(select=0 if EVENTS else None)
                self.schedule(delay=200)

        def save_config_dialog(self):
            p = filedialog.asksaveasfilename(defaultextension=".json", initialfile="calendar_config.json",
                                             filetypes=[("JSON", "*.json")])
            if p:
                self.save_config_file(p)
                self.status.set(f"Config saved: {p}")

        def on_close(self):
            try:
                self.save_config_file(CFG_FILE)      # آخرین حالت خودکار ذخیره می‌شه
            except Exception:
                pass
            self.worker.jobs.put(None)
            self.root.destroy()

    root = tk.Tk()
    try:
        ttk.Style().theme_use("vista" if os.name == "nt" else "clam")
    except Exception:
        pass
    app = App(root)
    root.mainloop()
    return app


if __name__ == "__main__":
    if "--cli" in sys.argv:
        cli()
    else:
        gui()