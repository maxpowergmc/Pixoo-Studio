"""Network rate units and compact 16 x 16 readout."""
import math
import re
from .display import frame

UNITS = ("MB/s", "kB/s", "MiB/s", "KiB/s", "GB/s", "Mbit/s", "Gbit/s", "B/s")


def factor(unit):
    """Bytes per second per source unit. Case distinguishes b from B."""
    match = re.fullmatch(r"([kKMGT]?)(i?)(bytes?|Bytes?|bits?|B|b)(?:/s|ps|/sec)", str(unit).replace(" ", ""))
    if not match:
        return None
    prefix, binary, size = match.groups()
    scale = (1024 if binary else 1000) ** (" KMGT".index(prefix.upper()) if prefix else 0)
    return scale / 8 if size == "b" or size.startswith("bit") else scale


def rate(state, slot):
    if state is None:
        return None
    scale = factor(state.attributes.get("unit_of_measurement"))
    if not scale:
        return None
    try:
        value = float(state.state) * scale / factor(slot.get("unit", "MB/s"))
    except (TypeError, ValueError, OverflowError):
        return None
    if not math.isfinite(value) or value < 0 or (slot.get("hideIdle", True) and not value):
        return None
    return value


def readout(value, unit):
    if value > 9999:
        digits = "HIGH"
    elif 0 < value < .001:
        digits = "LOW"
    else:
        precision = 3 if value < 1 else 2 if value < 10 else 1 if value < 100 else 0
        digits = f"{value:.{precision}f}"
        if "." in digits:
            digits = digits.rstrip("0").rstrip(".")
    # Keep four glyphs. Custom lowercase b distinguishes bits from bytes.
    short = unit.replace("bit", "b").replace("iB/", "iB")
    packet = frame([digits, short])
    for column, symbol in enumerate(short):
        if symbol in ("b", "i"):
            for y, bits in enumerate("44657" if symbol == "b" else "20222"):
                packet[len(packet) - 64 + 4*(9+y) + column] = sum(2 * 4**x for x in range(3) if int(bits) & (4 >> x))
    return packet, f"{digits} {unit}"
