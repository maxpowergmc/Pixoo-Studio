"""Static Pixoo 16x16 frames and English messages."""

import math
from .units import temperature
import unicodedata
from datetime import datetime, timezone
from zoneinfo import ZoneInfo


def clean(s):
    return " ".join(
        unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().split()
    )


FONT = dict(
    zip(
        "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ- .!?/:",
        [
            "75557",
            "26227",
            "71747",
            "71717",
            "55711",
            "74717",
            "74757",
            "71122",
            "75757",
            "75717",
            "25755",
            "65656",
            "34443",
            "65556",
            "74647",
            "74644",
            "34553",
            "55755",
            "72227",
            "11152",
            "55655",
            "44447",
            "57755",
            "57555",
            "25552",
            "65644",
            "25573",
            "65655",
            "34216",
            "72222",
            "55557",
            "55552",
            "55575",
            "55255",
            "55222",
            "71247",
            "00700",
            "00000",
            "00002",
            "22202",
            "71202",
            "11244",
            "02020",
        ],
    )
)


FONT["+"] = "02720"


def glyphs(s):
    s = clean(s).upper()
    if s.count(".") == 1 and s.replace(".", "").lstrip("-").isdigit():
        return s.replace(".", "")[:4], s.index(".") - 1
    return s[:4], -1


def frame(rows, alarm=False, value_rgb=None):
    base = [
        68,
        0,
        10,
        10,
        4,
        170,
        83,
        0,
        0,
        0,
        0,
        4,
        0,
        0,
        0,
        255,
        158,
        24,
        0,
        200,
        255,
        255,
        36,
        22,
    ]
    if value_rgb is not None:
        base[18:21] = value_rgb
    buf = [0] * 64
    for i, line in enumerate(rows[:2]):
        degrees = line.endswith(("°C","°F"))
        if degrees:
            line = line[:-2] + line[-1]
        s, dot = glyphs(line)
        # Keep leading spaces used to align values.
        if len(line.replace(".", "")) == 4 and line.isascii():
            s = line.upper().replace(".", "")
            dot = line.find(".") - 1
        color = 3 if alarm else i + 1
        y = 5 if len(rows) == 1 else i * 8 + 1
        if degrees:
            y += 1
            for top in (y-2, y-1):
                buf[4*top+3] |= color * 5
        for j, c in enumerate(s[:4]):
            for k, b in enumerate(FONT.get(c, FONT["?"])):
                buf[4 * (y + k) + j] = color * sum(
                    4**(x + int(degrees and j == 3)) for x in range(3) if int(b) & (4 >> x)
                )
            if j == dot:
                buf[4 * (y + 5) + j] = 64 * color
    return base + buf


def fmt(v):
    try:
        n = float(v)
        if not math.isfinite(n):
            return "--"
        if abs(n) > 999999999:
            return "HI"
        if abs(n) < 0.05:
            return "0"
        return (
            str(round(n, 1))
            if abs(n) < 100 and round(n, 1) != round(n)
            else str(round(n))
        )
    except (TypeError, ValueError):
        return clean(v).upper() or "--"


def row(label, value):
    v = fmt(value)
    if not v.replace(".", "", 1).lstrip("-").isdigit():
        return (label[:1] + " " + v if len(v) <= 2 else v)[:4]
    width = len(v.replace(".", ""))
    if width > 4:
        return "HIGH"
    return v if width == 4 else label[:1] + " " * (3 - width) + v


def countdown(slot, zone, now):
    dt = datetime.fromisoformat(slot["date"])
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=ZoneInfo(zone))
    if dt.astimezone(timezone.utc).astimezone(dt.tzinfo) != dt:
        raise ValueError("Invalid local time")
    left = math.ceil(dt.timestamp() - now)
    title = clean(slot.get("name", ""))
    tag = clean(slot.get("tag", ""))[:4] or title[:4]
    if left <= 0:
        return [tag, "DONE"], title + " - DONE"
    days, t = divmod(left, 86400)
    h, t = divmod(t, 3600)
    m, s = divmod(t, 60)
    unit, n = ("D", days) if days else ("H", h) if h else ("M", m) if m else ("S", s)
    return [tag, row(unit, n)], f"{title} - " + (f"{days}D " if days else "") + (
        f"{h}H " if days or h else ""
    ) + (f"{m}M" if left >= 60 else f"{s}S")


def pixels(grid, palette):
    return (
        [68, 0, 10, 10, 4, 170, 83, 0, 0, 0, 0, 4, 0, 0, 0]
        + [v for rgb in palette for v in rgb]
        + [
            sum(grid[y][x + j] << (2 * j) for j in range(4))
            for y in range(16)
            for x in range(0, 16, 4)
        ]
    )


def draw(g, x, y, text, c):
    for i, k in enumerate(clean(text).upper()):
        for r, v in enumerate(FONT.get(k, FONT["?"])):
            for j in range(3):
                if int(v) & (4 >> j) and 0 <= x + i * 4 + j < 16:
                    g[y + r][x + i * 4 + j] = c


MINI = {
    'Clear': '0004000 0400040 0044400 4044404 0044400 0400040 0004000',
    'Mostly clear': '0004000 0400040 0044400 4044404 0044430 0403333 0033333',
    'Partly cloudy': '0040000 4040400 0444030 4444333 0433333 0333333 3333333',
    'Overcast': '0000000 0003300 0033330 0333330 3333333 3333333 0000000',
    'Rain': '0003300 0033330 0333333 3333333 0000000 0505050 5050500',
    'Showers': '0400330 4443333 0433333 0333333 0000000 0505050 5050500',
    'Drizzle': '0003300 0033330 0333333 3333333 0000000 0050050 0000000',
    'Storm': '0003300 0033330 0333333 3334333 0044000 0004400 0004000',
    'Snow': '3003003 0303030 0033300 3333333 0033300 0303030 3003003',
    'Sleet': '0003300 0033330 0333333 3333333 0000030 0500333 5000030',
    'Hail': '0003300 0033330 0333333 3334333 0044000 0304430 0004000',
    'Fog': '0000000 3333330 0000000 0333333 0000000 3333330 0000000',
    'Wind': '0000330 0000003 3333330 0000000 3333300 0000030 0003300',
    'Night': '0033000 0330000 0330004 0330000 0333003 0033333 0003330',
}

def clock_picture(dt, tag, color, layout="Single row", seconds=False, corner=None, minute_color=None, second_color=None):
    """Fixed one-pixel strokes. Keep the two lower tiles independent."""
    rgb = list(bytes.fromhex(color[1:]))
    g = [[0] * 16 for _ in range(16)]
    minutes = list(bytes.fromhex((minute_color or color)[1:]))
    seconds_rgb = list(bytes.fromhex((second_color or color)[1:]))
    # Weather uses indices 3–5. Keep minutes and the short label independent.
    hh, mm, ss = dt.strftime("%H %M %S").split()
    tile = corner is not None
    title = "" if tile else clean(tag).upper()[:4]

    def pair(text, x, y, height, ink=1, width=3):
        for i, digit in enumerate(text):
            src = FONT[digit]
            for dy in range(height):
                mid = height//2
                idx = 0 if dy==0 else 4 if dy==height-1 else 2 if dy==mid else 1 if dy<mid else 3
                for dx in range(width):
                    bit = 0 if dx==0 else 2 if dx==width-1 else 1
                    on = int(src[idx]) & (4 >> bit)
                    if digit=='1':
                        on = dx==width//2 or dy==height-1 or (dy==1 and dx==width//2-1)
                    if digit=='7':
                        on = dy==0 or dx==width-1-(dy*2//height)
                    if on:
                        g[y+dy][x+i*(width+1)+dx]=ink

    def small_seconds(y):
        if not title:
            pair(ss,9,y,5,2)
            return
        tiny=("7557","2627","7347","7317","5571","7617","4677","7122","7577","7571")
        for i,k in enumerate(ss):
            for r,bits in enumerate(tiny[int(k)]):
                for col in range(3):
                    if int(bits)&(4>>col):
                        g[y+r][9+4*i+col]=2

    if title:
        x=(17-4*len(title))//2
        if seconds or layout=='Stacked':
            for j,char in enumerate(title):
                f=FONT.get(char,FONT['?'])
                for y,v in enumerate(f[0:3]+f[4]):
                    for b in range(3):
                        if int(v)&(4>>b):g[y][x+4*j+b]=7
        else:draw(g,x,0,title,7)
    if layout=='Stacked':
        y1,y2,h=(5,11,5) if title else (0,9,7)
        x,width=(0,3) if seconds or tile else (2,5)
        pair(hh,x,y1,h,width=width)
        pair(mm,x,y2,h,6,width=width)
        if seconds:small_seconds(10 if tile else 8 if title else 5)
    else:
        if seconds or tile:
            y,h=(5,5) if title else (0,7)
            if seconds: small_seconds(12 if title else 10)
        else:
            y,h=(7,7) if title else (4,7)
        pair(hh,0,y,h)
        pair(mm,9,y,h,6)
        for offset in (1,h-2):g[y+offset][7]=1
    dim=[round(n*.72) for n in rgb]
    if not tile and not title:
        compact = [[3 if v == 6 else v for v in line] for line in g]
        return pixels(compact, [rgb, seconds_rgb, minutes])
    if layout == "Stacked":
        left, top = 9, (0 if seconds else 4)
    else:
        left, top = (0 if seconds else 4), 9
    if isinstance(corner,int):
        # An amber pair denotes days. A plus above the pair means >99.
        pair(f"{min(99,max(0,corner)):02d}",left,top+(3 if top==0 and corner>99 else 2),5,4)
        if corner>99:
            for x in (2,3,4):g[max(1,top)][left+x]=4
            g[max(1,top)-1][left+3]=g[max(1,top)+1][left+3]=4
    elif corner in MINI:
        for y,line in enumerate(MINI[corner].split()):
            for x,v in enumerate(line):g[top+y][left+x]=int(v)
    elif tile:
        draw(g,left+2,top+1,'?',3)
    palette=[0,0,0]+rgb+seconds_rgb+[194,231,255,255,172,26,35,135,255]+minutes+dim
    packed=sum(v<<(3*i) for i,v in enumerate(v for line in g for v in line))
    return [68,0,10,10,4,170,127,0,0,0,0,8]+palette+list(packed.to_bytes(96,'little'))

# 7 x 9 icons. 1 = sky, 2 = warm, 3 = cold.
ICONS = {
    "Clear": [
        "0002000",
        "0200020",
        "0022200",
        "0022200",
        "2022202",
        "0022200",
        "0022200",
        "0200020",
        "0002000",
    ],
    "Mostly clear": [
        "0002000",
        "0200020",
        "0022200",
        "2022202",
        "0022200",
        "0000110",
        "0201111",
        "0011111",
        "0000000",
    ],
    "Partly cloudy": [
        "0020000",
        "2020200",
        "0222000",
        "2222200",
        "0222110",
        "0011111",
        "0111111",
        "1111111",
        "0000000",
    ],
    "Overcast": [
        "0000000",
        "0001100",
        "0011110",
        "0011110",
        "0111111",
        "1111111",
        "1111111",
        "0000000",
        "0000000",
    ],
    "Wind": [
        "0000110",
        "0000001",
        "0111110",
        "0000000",
        "1111111",
        "0000000",
        "0111100",
        "0000010",
        "0001100",
    ],
    "Fog": [
        "0000000",
        "1111110",
        "0000000",
        "0011111",
        "0000000",
        "1111100",
        "0000000",
        "0111111",
        "0000000",
    ],
    "Snow": [
        "0001000",
        "0101010",
        "1001001",
        "0101010",
        "0011100",
        "0101010",
        "1001001",
        "0101010",
        "0001000",
    ],
    "Storm": [
        "0001100",
        "0011110",
        "0111111",
        "1111111",
        "0002000",
        "0022000",
        "0022200",
        "0002000",
        "0020000",
    ],
    "Drizzle": [
        "0001100",
        "0011110",
        "0111111",
        "1111111",
        "0000000",
        "0030030",
        "0000000",
        "0300300",
        "0000000",
    ],
    "Rain": [
        "0001100",
        "0011110",
        "0111111",
        "1111111",
        "0000000",
        "0303030",
        "0303030",
        "0000000",
        "3030300",
    ],
    "Showers": [
        "0200000",
        "2220110",
        "0201111",
        "0111111",
        "1111111",
        "0000000",
        "0303030",
        "0303030",
        "0000000",
    ],
    "Sleet": [
        "0001100",
        "0011110",
        "0111111",
        "1111111",
        "0000000",
        "0300100",
        "0301110",
        "0000100",
        "0300000",
    ],
    "Hail": [
        "0001100",
        "0011110",
        "0111111",
        "1111111",
        "0002000",
        "0122010",
        "0022200",
        "0002000",
        "0100010",
    ],
    "Unknown": [
        "0111100",
        "1000010",
        "0000100",
        "0001000",
        "0001000",
        "0000000",
        "0001000",
        "0000000",
        "0000000",
    ],
}


def condition(code, wind):
    if code in (0, 1, 2, 3):
        if wind is not None and wind >= 35:
            return "Wind"
        return ("Clear", "Mostly clear", "Partly cloudy", "Overcast")[int(code)]
    if code in (45, 48):
        return "Fog"
    if code in (71, 73, 75, 77, 85, 86):
        return "Snow"
    if code in (56, 57, 66, 67):
        return "Sleet"
    if code in (96, 99):
        return "Hail"
    if code == 95:
        return "Storm"
    if code in (51, 53, 55):
        return "Drizzle"
    if code in (80, 81, 82):
        return "Showers"
    if code in (61, 63, 65):
        return "Rain"
    return "Unknown"


# Pure pixel art for the wide and compact layouts. The short form reserves
# the first four scanlines for a city code.
WIDE = {
    "Clear": [
        "00000200000",
        "02000200020",
        "00002220000",
        "00022222000",
        "22022222022",
        "00022222000",
        "00002220000",
        "02000200020",
        "00000200000",
    ],
    "Mostly clear": [
        "00002000000",
        "02002002000",
        "00022200000",
        "00222220000",
        "20222220200",
        "00222221100",
        "00022111110",
        "02001111111",
        "00011111111",
    ],
    "Partly cloudy": [
        "00020000000",
        "02020200000",
        "00222000000",
        "22222201110",
        "00222111111",
        "02011111111",
        "00111111111",
        "01111111111",
        "00111111110",
    ],
    "Overcast": [
        "000001111000",
        "000011111100",
        "000111111110",
        "011111111110",
        "111111111111",
        "111111111111",
        "011111111110",
    ],
    "Rain": [
        "00001111000",
        "00011111100",
        "01111111110",
        "11111111111",
        "01111111110",
        "00000000000",
        "00300300300",
        "03003003000",
        "30030030000",
    ],
    "Storm": [
        "00001111000",
        "00011111100",
        "01111111110",
        "11111111111",
        "01111221110",
        "00002200000",
        "00022222000",
        "00000220000",
        "00002000000",
        "00020000000",
    ],
    "Wind": [
        "0000011100000",
        "0000000010000",
        "0111111100000",
        "0000000000010",
        "1111111111110",
        "0000000000000",
        "0011111110000",
        "0000000001000",
        "0000000110000",
    ],
    "Fog": [
        "011111111100",
        "000000000000",
        "000111111111",
        "000000000000",
        "111111111000",
        "000000000000",
        "001111111110",
    ],
    "Snow": [
        "000010000",
        "010010010",
        "001010100",
        "100111001",
        "011111110",
        "100111001",
        "001010100",
        "010010010",
        "000010000",
    ],
}
# Five columns for the icon, eleven for three 3x5 glyphs with spacing.
# Use cyan lettering to distinguish the code from adjacent clouds.
COMPACT = {
    "Clear":         ("00000","20202","02220","22222","02220","20202","00000"),
    "Mostly clear":  ("00200","20202","02220","22220","02110","01110","11110"),
    "Partly cloudy": ("02000","22200","02110","01110","11110","11110","00000"),
    "Overcast":      ("00000","00100","01110","11110","11110","01110","00000"),
    "Rain":          ("00100","01110","11111","11110","00000","30300","30300"),
    "Showers":       ("02000","22210","02111","11110","00000","30300","30300"),
    "Drizzle":       ("00100","01110","11111","11110","00000","03000","00030"),
    "Sleet":         ("00100","01110","11111","11110","00000","03010","30100"),
    "Hail":          ("00100","01110","11111","11110","00000","01010","00100"),
    "Storm":         ("00100","01110","11111","00200","02220","00200","02000"),
    "Wind":          ("00110","00001","11110","00000","11110","00001","00110"),
    "Snow":          ("00000","10101","01110","11111","01110","10101","00000"),
    "Fog":           ("00000","11111","00000","01110","00000","11110","00000"),
    "Unknown":       ("01100","10010","00010","00100","01000","00000","01000"),
}


def sky(icon, hi, lo, code="", unit="°C"):
    g = [[0] * 16 for _ in range(16)]
    code = clean(code).upper()[:3]
    if icon not in ICONS:
        icon = "Unknown"
    if code:
        art = COMPACT[icon]
        x0, y0 = 0, 1
        draw(g, 17 - 4 * len(code), 4, code, 3)
    else:
        art = WIDE.get(icon, ICONS[icon])
        x0, y0 = (16 - len(art[0])) // 2, (10 - len(art)) // 2
    for y, bits in enumerate(art):
        for x, v in enumerate(bits):
            g[y0 + y][x0 + x] = int(v)
    # Fit the shared unit after the high. Narrow ones only when needed.
    palette = [[194, 231, 255], [255, 168, 24], [0, 194, 255]]
    readings = [str(round(v)) if v is not None else "--" for v in (lo, hi)]
    for narrow in (False, True):
        widths = [4 * len(n) - 1 - (2 * n.count("1") if narrow else 0)
                  for n in readings]
        if sum(widths) + 5 > 16:
            continue
        x = min(2, 11 - sum(widths))
        for n, color in zip(readings, (3, 2)):
            for digit in n:
                if narrow and digit == "1":
                    for y in range(11, 16):
                        g[y][x] = color
                    x += 2
                else:
                    draw(g, x, 11, digit, color)
                    x += 4
            if color == 3:
                x = 12 - widths[1]
        draw(g, 13, 11, "F" if unit == "°F" else "C", 1)
        return pixels(g, palette)

    # Wide pairs use the entire row for the numbers.
    for x, val, c in ((0, lo, 3), (9, hi, 2)):
        n = str(round(val)) if val is not None else "--"
        if len(n) == 3 and n.startswith("1"):
            # Reserve nine columns for three digits when the low fits in seven.
            if x and (lo is None or round(lo) < 100):
                for y in range(11, 16):
                    g[y][7] = c
                draw(g, 9, 11, n[1:], c)
            else:
                start = 8 if x else 0
                for y in range(11, 16):
                    g[y][start] = c
                draw(g, start+1, 11, n[1:], c)
        elif len(n) == 3 and n.startswith("-"):
            # Compress the tens digit to two columns for -10 through -99.
            g[13][x] = g[13][x + 1] = c
            for y, b in enumerate(FONT[n[1]]):
                if int(b) & 6:
                    g[11 + y][x + 2] = c
                if int(b) & 1:
                    g[11 + y][x + 3] = c
            draw(g, x + 4, 11, n[2], c)
        else:
            if len(n) > 2:
                n = "--"
            draw(g, x + (2 if len(n) == 1 else 0), 11, n, c)
    return pixels(g, palette)


def city_code(city):
    name = clean(city.get("name", "")).upper()
    known = {
        "NEW YORK": "NYC",
        "NEW YORK CITY": "NYC",
        "BARCELONA": "BCN",
        "BANGKOK": "BKK",
        "AMSTERDAM": "AMS",
        "LONDON": "LON",
        "TOKYO": "TYO",
        "MADRID": "MAD",
        "PARIS": "PAR",
        "BERLIN": "BER",
        "VALENCIA": "VLC",
    }
    return (
        city.get("code")
        or known.get(name)
        or "".join(x for x in name if x.isalpha())[:3]
    ).upper()[:3]


def image_countdown(bitmap, label, value_rgb=None, *, right=False):
    # 16-colour Pixoo single image. 160 pixels are stored as RGB hex.
    raw = bytes.fromhex(bitmap)
    colors = [tuple(raw[i : i + 3]) for i in range(0, len(raw), 3)]

    def distance(a, b):
        return sum((x - y) ** 2 for x, y in zip(a, b))

    palette = [(0, 0, 0), tuple(value_rgb or (0, 210, 255))]
    from collections import Counter

    counts = Counter(colors)
    nearest = {c: min(distance(c, p) for p in palette) for c in counts}
    while len(palette) < 16:
        chosen = max(nearest, key=lambda c: nearest[c] * math.sqrt(counts[c]))
        if nearest[chosen] == 0:
            break
        palette.append(chosen)
        for c in counts:
            nearest[c] = min(nearest[c], distance(c, chosen))
    lookup = {
        c: min(range(len(palette)), key=lambda i: distance(c, palette[i]))
        for c in counts
    }
    palette.extend([(0, 0, 0)] * (16 - len(palette)))
    grid = [[0] * 16 for _ in range(16)]
    for i, c in enumerate(colors):
        grid[i // 16][i % 16] = lookup[c]
    draw(grid, 17 - 4 * len(label) if right else 0, 11, label, 1)
    return (
        [68, 0, 10, 10, 4, 170, 183, 0, 0, 0, 0, 16]
        + [v for rgb in palette for v in rgb]
        + [line[j] + 16 * line[j + 1] for line in grid for j in range(0, 16, 2)]
    )


def weather(resp, today, s, place):
    from datetime import timedelta

    out = []
    daily = resp["daily"]
    for off in {
        "Now": [-1],
        "Today": [0],
        "Tomorrow": [1],
        "Both": [0, 1],
        "All": [-1, 0, 1],
    }[s["day"]]:
        key = (today + timedelta(days=max(0, off))).isoformat()
        if key not in daily["time"]:
            continue
        i = daily["time"].index(key)
        units = resp.get("daily_units", {})
        def reading(key):
            return temperature(daily[key][i], units.get(key, "°C"), s.get("tempUnit", "°C"))
        hi = reading("temperature_2m_max")
        lo = reading("temperature_2m_min")
        if off == -1:
            cur = resp["current"]
            icon = condition(cur["weather_code"], cur["wind_speed_10m"])
        else:
            icon = condition(daily["weather_code"][i], daily["wind_speed_10m_max"][i])
        out.append(
            (
                sky(icon, hi, lo, s.get("resolved", "") if s.get("showCode") else "", s.get("tempUnit", "°C")),
                place
                + " · "
                + {-1: "Now", 0: "Today", 1: "Tomorrow"}[off]
                + " · "
                + icon,
            )
        )
    return out

def shift_frame(packet, offset):
    """Scroll each packed row left with a two-column gap between repeats."""
    offset %= 18
    if not offset:
        return packet
    size = packet[11]
    bits = size.bit_length() - 1
    stride = bits * 2
    start = 12 + size * 3
    result = packet[:start]
    mask = (1 << (16 * bits)) - 1
    for pos in range(start, len(packet), stride):
        row = int.from_bytes(bytes(packet[pos:pos + stride]), "little")
        shifted = (row >> (offset * bits)) | (row << ((18 - offset) * bits))
        result.extend((shifted & mask).to_bytes(stride, "little"))
    return result


def marquee(text, rgb):
    """Yield every 16-column viewport, keeping the final glyph fully visible."""
    symbols = {"|":"22222", "%":"51245", "_":"00007", "b":"44655", "i":"20222",
               ",":"00024", "=":"07070", "(": "24442", ")":"21112",
               "@":"25743", "#":"57575", "'":"22000", "*":"05250"}
    columns = []
    # Preserve the degree symbol through ASCII normalization.
    symbols["°"] = "66000"
    for char in "°".join(clean(part) for part in text.split("°")):
        glyph = symbols.get(char, FONT.get(char.upper(), FONT["?"]))
        columns.extend([[int(row) >> bit & 1 for row in glyph] for bit in (2,1,0)])
        columns.append([0]*5)
    columns = columns[:-1]
    if len(columns) < 16:
        columns = [[0]*5]*((16-len(columns))//2) + columns
    for start in range(max(1, len(columns)-15)):
        grid = [[0]*16 for _ in range(16)]
        for x,col in enumerate(columns[start:start+16]):
            for y,on in enumerate(col):
                grid[3+y*2][x] = grid[4+y*2][x] = on
        yield pixels(grid, [rgb, [0,0,0], [0,0,0]])
