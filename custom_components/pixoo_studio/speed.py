"""Network rate units and compact 16 x 16 readout."""
import math
import re
from .display import FONT, frame, glyphs, pixels

UNITS = ("MB/s", "kB/s", "MiB/s", "KiB/s", "GB/s", "Mbit/s", "Gbit/s", "B/s")


def factor(unit):
    """Bytes per second per source unit. Case distinguishes b from B."""
    match = re.fullmatch(r"([kKmMgGtTpPeEzZyY]?)([iI]?)([bB]|(?i:bytes?|bits?))(?i:(?:/|p|per)(?:s|sec|second)s?)", re.sub(r"\s+", "", str(unit)))
    if not match:
        return None
    prefix, binary, size = match.groups()
    scale = (1024 if binary else 1000) ** (" KMGTPEZY".index(prefix.upper()) if prefix else 0)
    return scale / 8 if size == "b" or size.lower().startswith("bit") else scale


def rate(state, slot, key="a"):
    if state is None:
        return None
    scale = factor(state.attributes.get("unit_of_measurement"))
    if not scale and state.attributes.get("device_class") == "data_rate":
        scale = factor(slot.get(key+"InputUnit"))
    if not scale:
        return None
    try:
        value = float(state.state) * scale / factor(slot.get("unit", "MB/s"))
    except (TypeError, ValueError, OverflowError):
        return None
    if not math.isfinite(value) or value < 0 or (slot.get("hideIdle", True) and not value):
        return None
    return value


def format_rate(value):
    if value > 9999:
        digits = "HIGH"
    elif 0 < value < .001:
        digits = "LOW"
    else:
        precision = 3 if value < 1 else 2 if value < 10 else 1 if value < 100 else 0
        digits = f"{value:.{precision}f}"
        if "." in digits:
            digits = digits.rstrip("0").rstrip(".")
    return digits


def readout(value, unit):
    digits = format_rate(value)
    # Keep four glyphs. Custom lowercase b distinguishes bits from bytes.
    short = unit.replace("bit", "b").replace("iB/", "iB")
    packet = frame([digits, short])
    for column, symbol in enumerate(short):
        if symbol in ("b", "i"):
            for y, bits in enumerate("44657" if symbol == "b" else "20222"):
                packet[len(packet) - 64 + 4*(9+y) + column] = sum(2 * 4**x for x in range(3) if int(bits) & (4 >> x))
    return packet, f"{digits} {unit}"


def readings(states, slot):
    """Keep row positions stable when just one source is unavailable."""
    values = tuple(rate(states.get(slot[key]), slot, key) for key in ("a", "b") if slot.get(key))
    return values if any(v is not None for v in values) else None


# Four rows per line, with separate colors for codes and values.
_SMALL = {k: v[:2] + v[3:] for k, v in FONT.items()}
_SMALL.update(dict(zip("0123456789", (
    "7557", "2627", "7347", "7317", "5571", "7617", "4757", "7122", "7577", "7571",
))))
_SMALL.update(A="2575", B="6656", E="7647", F="7644", G="3453", H="5755",
              K="5655", P="6564", R="6565", S="3616", X="5255", Y="5522",
              Z="7247", Q="2553", M="5775", N="7555", **{"-":"0070"})


def compact(grid, top, text, color, right=False):
    chars, dot = glyphs(text)
    start = (4 - len(chars)) * 4 if right else 0
    wide = {"N": "9db9", "M": "9ff9", "W": "99f6", "S": "7c3e"}
    for pos, char in enumerate(chars):
        x = start + 4 * pos + (1 if not right and pos and chars[0] in wide else 0)
        use_wide = not right and char in wide and (pos == 0 or x == 8)
        width = 4 if use_wide else 3
        pattern = wide[char] if use_wide else _SMALL[char]
        for y, row in enumerate(pattern):
            for dx in range(width):
                if int(row, 16) & (1 << (width-1-dx)):
                    grid[top+y][x+dx] = color
        if pos == dot:
            grid[top+3][x+3] = 1 if top == 4 else 2


def transfer_frame(values, slot):
    unit = slot["unit"]
    if len(values) == 1 and not slot.get("aCode") and slot.get("aDirection", "None") == "None":
        return readout(values[0], unit)
    grid = [[0] * 16 for _ in range(16)]
    parts = []
    for row, value in enumerate(values):
        key = "ab"[row]
        label = slot.get(key+"Code", "").upper()
        direction = slot.get(key+"Direction", "None")
        marker = {"Download": "DL ", "Upload": "UL ", "None": ""}[direction]
        digits = format_rate(value) if value is not None else "--"
        parts.append(f"{label} {marker}{digits}" + (f" {unit}" if value is not None else ""))
        top = row * 8
        compact(grid, top, label, row+1)
        if marker:
            for y, bits in enumerate("2252" if direction == "Download" else "2522"):
                for dx in range(3):
                    if int(bits) & (4 >> dx):
                        grid[top+y][13+dx] = row+1
        if len(values) == 1:
            packet = readout(value, unit)[0]
            for y in range(6):
                grid[4+y] = [3 if b >> j & 3 else 0 for b in packet[28+y*4:32+y*4] for j in (0,2,4,6)]
            for y in range(5):
                grid[11+y] = [2 if b >> j & 3 else 0 for b in packet[60+y*4:64+y*4] for j in (0,2,4,6)]
        else:
            compact(grid, top+4, digits, 3, right=True)
    return pixels(grid, [[0, 211, 255], [255, 158, 24], [255, 255, 255]]), "  |  ".join(parts)
