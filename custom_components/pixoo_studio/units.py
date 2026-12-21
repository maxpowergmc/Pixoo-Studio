"""Display numeric storage states without changing Home Assistant."""
import math

SCALES = {"B": 1}
for power, prefix in enumerate("KMGTPEZY", 1):
    SCALES[("k" if prefix == "K" else prefix) + "B"] = 1000 ** power
    SCALES[prefix + "iB"] = 1024 ** power
SCALES["KB"] = 1000


def storage_value(value, source, target):
    if target not in SCALES or source not in SCALES:
        return None
    try:
        n = float(value) * SCALES[source] / SCALES[target]
    except (TypeError, ValueError, OverflowError):
        return None
    if not math.isfinite(n) or n < 0:
        return None
    if n == 0:
        return "0"
    if n < .001:
        return "LOW"
    if n >= 9999.5:
        return "HIGH"
    precision = 3 if n < 10 else 2 if n < 100 else 1 if n < 1000 else 0
    text = f"{n:.{precision}f}"
    return text.rstrip("0").rstrip(".") if precision else text


def temperature_unit(unit, device_class=None):
    raw = "".join(str(unit).split()).upper()
    if raw in ("°C", "℃", "CELSIUS") or (raw == "C" and device_class == "temperature"):
        return "°C"
    if raw in ("°F", "℉", "FAHRENHEIT") or (raw == "F" and device_class == "temperature"):
        return "°F"
    return "K" if raw == "K" else None


def temperature(value, source, target):
    if value is None:
        return None
    try:
        n = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(n):
        return None
    if source in ("°F", "F", "℉"):
        c = (n - 32) / 1.8
    elif source == "K":
        c = n - 273.15
    elif source in ("°C", "C", "℃"):
        c = n
    else:
        return None
    if target == "K":
        return c + 273.15
    return c * 1.8 + 32 if target == "°F" else c
