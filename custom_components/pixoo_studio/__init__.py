"""Admin dashboard and background rotation for the Bluetooth Pixoo."""

import asyncio, logging, time, re, math
from pathlib import Path
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from homeassistant.components import frontend, websocket_api as ws
from homeassistant.components.http import StaticPathConfig
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.core import callback
from homeassistant.util import slugify
from .units import SCALES, storage_value, temperature, temperature_unit
from .local import local_weather
from .speed import factor, UNITS, readings, transfer_frame
from .effects import EFFECTS, KITT, motion_frame
from .display import (
    clean,
    frame,
    fmt,
    row,
    countdown,
    weather,
    clock_picture,
    condition,
    city_code,
    image_countdown,
    shift_frame, marquee,
)

DOMAIN = "pixoo_studio"
CONFIG_SCHEMA = cv.empty_config_schema(DOMAIN)
LOG = logging.getLogger(__name__)
DEFAULT = dict(
    active=False,
    alerts=False,
    mode="Rotation",
    style="Fixed",
    day=60,
    night=10,
    start=7,
    end=23,
    cities=[],
    slots=[
        dict(
            kind="Clock",
            color="#26d9ff",
            tag="",
            duration=15,
            style="Default",
            enabled=True,
        )
    ],
    rev=0,
)
ALERTS = ("1", "2", "3", "4")


def devices(hass):
    result = {}
    for entry in hass.config_entries.async_entries("divoom"):
        if entry.disabled_by is None:
            result[entry.entry_id] = entry.title
    return result


def target(hass, config):
    chosen = config.get("displayId")
    entries = devices(hass)
    require(chosen and chosen in entries, "Select a configured Divoom display and save")
    entry = hass.config_entries.async_get_entry(chosen)
    return slugify(entry.data.get("name") or entry.title)



def alerts(c):
    return {c["alert"+key]: clean(c.get("label"+key,"")).upper()[:4] or "A"+key for key in ALERTS if c.get("alert"+key)}


def require(value, reason):
    if not value:
        raise ValueError(reason)


def number(v, lo, hi):
    return type(v) == int and lo <= v <= hi


def validate_notice(rule):
    require(isinstance(rule, dict), "Invalid notification")
    require(rule.get("repeat", "Auto") in ("Auto", "Positive", "Always", "Recent", "Off"),
            "Choose a rotation condition")
    require(number(rule.get("minutes", 15), 1, 1440), "Repeat for 1–1440 minutes")
    require(re.fullmatch(r"[a-z0-9_]+[.][a-z0-9_]+", rule.get("source", "")),
            "Select a notification source from the results")
    require(rule.get("style", "Fixed") in ("Fixed", "Scroll", "Default"), "Check display style")
    require(rule.get("trigger") in ("Increase", "Decrease", "Change", "On", "Equals", "Doorbell"),
            "Choose a notification trigger")
    if rule["trigger"] == "Doorbell":
        require(rule["source"].startswith(("binary_sensor.", "event.", "automation.")),
                "Choose a doorbell press sensor, event or automation")
        for part in ("text", "icon"):
            require(rule.get(part+"Effect", "Steady") in ("Steady", "Blink", "Alternate", "Both"),
                    "Choose a doorbell effect")
            color = rule.get(part+"Alt", "#ffba00")
            require(isinstance(color, str) and re.fullmatch("#[0-9a-fA-F]{6}", color),
                    "Choose a second doorbell color")
        require(rule.get("ringSpeed", "Normal") in ("Slow", "Normal", "Fast"),
                "Check the doorbell interval")
        require(isinstance(rule.get("ringType", ""), str), "Check the ring event type")
    require(rule["trigger"] != "Equals" or rule.get("match", "").strip(), "Enter a target state")
    require(number(rule.get("duration"), 1, 600), "Notification duration must be 1–600 seconds")
    require(re.fullmatch("[0-9a-fA-F]{960}", rule.get("image", "")), "Choose or draw an icon")
    for key in ("textColor", "iconColor"):
        require(re.fullmatch("#[0-9a-fA-F]{6}", rule.get(key, "")), "Check notification colors")
    for key in ("start", "end"):
        require(re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", rule.get(key, "")),
                "Choose quiet hours")
    for key in ("enabled", "priority", "counter", "quiet", "tint"):
        require(isinstance(rule.get(key), bool), "Check notification options")


def rang(rule, old, new):
    """Use only the selected button. Reject restores, stale events and releases."""
    if rule["source"].startswith("automation."):
        if old.state != "on" or new.state != "on":
            return False
        previous = old.attributes.get("last_triggered")
        current = new.attributes.get("last_triggered")
        if not current or previous == current:
            return False
        try:
            def stamp_of(v):
                return v if isinstance(v, datetime) else datetime.fromisoformat(v)
            stamp = stamp_of(current)
            return (stamp.tzinfo is not None and abs(time.time()-stamp.timestamp()) <= 30
                    and (not previous or stamp > stamp_of(previous)))
        except (ValueError, TypeError, OverflowError):
            return False
    if old.state == new.state or new.state in ("unknown", "unavailable", ""):
        return False
    if rule["source"].startswith("binary_sensor."):
        return old.state == "off" and new.state == "on"
    if old.state == "unavailable":
        return False
    try:
        stamp = datetime.fromisoformat(new.state)
        if stamp.tzinfo is None or abs(time.time() - stamp.timestamp()) > 30:
            return False
        if old.state != "unknown" and stamp <= datetime.fromisoformat(old.state):
            return False
    except (ValueError, TypeError, OverflowError):
        return False
    requested = rule.get("ringType", "").strip()
    return not requested or new.attributes.get("event_type") == requested


def matches(rule, old, new):
    if old == new or any(v in (None, "", "unknown", "unavailable") for v in (old, new)):
        return False
    trigger = rule["trigger"]
    if trigger == "Change":
        return True
    if trigger == "On":
        return new == "on"
    if trigger == "Equals":
        return new == rule["match"].strip()
    try:
        a, b = float(old), float(new)
    except ValueError:
        return False
    return math.isfinite(a) and math.isfinite(b) and (b > a if trigger == "Increase" else b < a)


def muted(rule, local_time):
    start, end = rule["start"], rule["end"]
    return rule["quiet"] and (start <= local_time < end if start <= end else
                              local_time >= start or local_time < end)


def notice_frame(rule, state):
    label = clean(rule.get("label", "")).upper()[:4]
    if rule["counter"]:
        try:
            n = float(state)
            if n.is_integer() and n >= 0:
                label = str(int(n)) if n <= 9999 else "999+"
            else:
                label = fmt(n)[:4]
        except (ValueError, TypeError):
            label = "--"
    icon = rule["image"]
    if rule["tint"]:
        icon = "".join(rule["iconColor"][1:] if pixel != "000000" else pixel
                       for pixel in re.findall(".{6}", icon))
    return image_countdown(icon, label, list(bytes.fromhex(rule["textColor"][1:])), right=True)


def ring_frame(rule, state, phase):
    """Preserve the original artwork and apply effects to a temporary copy."""
    view = rule.copy()
    for part in ("text", "icon"):
        mode = rule.get(part + "Effect", "Steady")
        blink = mode in ("Blink", "Both")
        if blink and phase % 2:
            color = "#000000"
        elif mode in ("Alternate", "Both") and (phase // (2 if blink else 1)) % 2:
            color = rule.get(part + "Alt", "#ffba00")
        else:
            continue
        view[part + "Color"] = color
        if part == "icon":
            view["tint"] = True
    return notice_frame(view, state)


def in_rotation(rule, value, received):
    mode = rule.get("repeat", "Auto")
    if mode == "Off":
        return False
    if mode == "Always":
        return True
    if mode == "Auto":
        if rule["trigger"] == "On":
            return value == "on"
        if rule["trigger"] == "Equals":
            return value == rule["match"].strip()
        mode = "Positive" if rule["counter"] and rule["trigger"] == "Increase" else "Recent"
    if mode == "Recent":
        return received is not None and time.monotonic() - received < rule.get("minutes", 15) * 60
    try:
        n = float(value)
        return math.isfinite(n) and n > 0
    except (ValueError, TypeError):
        return False


def playing(hass, c):
    if not c.get("music") or c["mode"] != "Rotation":
        return False
    if c.get("engine", "Mic") == "Mic":
        return True
    for entity_id in c.get("players", []):
        player = hass.states.get(entity_id)
        if not player or player.state != "playing":
            continue
        if not c.get("musicOnly", True):
            return True
        attrs = player.attributes
        kind = str(attrs.get("media_content_type", "")).lower()
        if kind in ("music", "track", "audio") or (
            kind in ("", "none", "unknown") and
            (attrs.get("media_artist") or str(attrs.get("app_name", "")).lower()
             in ("spotify", "apple music", "music"))
        ):
            return True
    return False


def migrate_effects(c):
    c["effectCount"] = 12
    c["visual"] = c.get("visual", 2) % 12
    for slot in c.get("slots", []):
        if slot.get("kind") == "Sound level":
            slot.pop("effect", None)
            slot.pop("animate", None)


def effect_family(c):
    # Old configurations coupled the trigger and the renderer.
    return c.get("family", "Studio" if c.get("engine") == "Playback" else "Native")


def validate_effect(c):
    require(isinstance(c.get("liveMic", False), bool), "Check microphone input")
    require(effect_family(c) in ("Studio", "Native"), "Choose an effect group")
    require(c.get("engine", "Mic") in ("Mic", "Playback"), "Choose a visualizer mode")
    require(number(c.get("motion", 0), 0, len(EFFECTS) - 1), "Choose a playback effect")
    count = c.get("effectCount", 12)
    require(count == 12, "Reload the panel for the 12 microphone effects")
    palettes = c.get("palettes", {})
    require(isinstance(palettes, dict) and all(
        key in {str(i) for i in range(len(EFFECTS))}
        and isinstance(colors, list) and len(colors) == 3
        and all(isinstance(v, str) and re.fullmatch(r"#[a-fA-F0-9]{6}", v) for v in colors)
        for key, colors in palettes.items()), "Check animation colors")
    require(number(c.get("visual", 2), 0, count - 1), "Choose an effect from the gallery")


def validate_sound_schedule(slot):
    mode = slot.get("schedule", "Always")
    require(mode in ("Always", "Daily", "Timer"), "Choose a sound schedule")
    if mode == "Always":
        return
    require(isinstance(slot.get("continuous", False), bool), "Check continuous mode")
    minutes = slot.get("limitMinutes", 0)
    require(number(minutes, 1 if mode == "Timer" else 0, 1440),
            "Set a timer from 1 to 1440 minutes, or 0 for a daily end time")
    if mode == "Timer":
        require(number(slot.get("timerUntil", 0), 0, 9999999999), "Check the timer deadline")
        return
    start, stop = slot.get("soundStart", ""), slot.get("soundEnd", "")
    pattern = r"(?:[01][0-9]|2[0-3]):[0-5][0-9]"
    require(re.fullmatch(pattern, start), "Choose a daily start time")
    require(stop or minutes, "Set an end time or a minute limit")
    if stop:
        require(re.fullmatch(pattern, stop) and start != stop, "Choose a different end time")


def sound_window(slot, now):
    """Return active end and next start as absolute timestamps in the HA zone."""
    if slot["schedule"] == "Timer":
        until = slot.get("timerUntil", 0)
        return (until if until > now.timestamp() else None), None

    def local(day, clock):
        hour, minute = map(int, clock.split(":"))
        return datetime(day.year, day.month, day.day, hour, minute, tzinfo=now.tzinfo)

    start, stop = slot["soundStart"], slot.get("soundEnd", "")
    today = now.date()
    stamp = now.timestamp()
    end = upcoming = None
    for offset in (-1, 0, 1):
        day = today + timedelta(days=offset)
        begin = local(day, start).timestamp()
        if begin > stamp:
            upcoming = begin
            break
        limits = []
        if stop:
            limits.append(local(day + timedelta(days=int(stop < start)), stop).timestamp())
        if slot.get("limitMinutes"):
            limits.append(begin + slot["limitMinutes"] * 60)
        if min(limits) > stamp:
            end = min(limits)
    return end, upcoming


def validate(hass, c):
    validate_effect(c)
    thumbs = c.get("effectPhotos", {})
    require(isinstance(thumbs, dict) and len(thumbs) <= 256 and all(
        isinstance(k, str) and re.fullmatch(r"[0-9]{1,3}", k) and int(k) <= 255
        and isinstance(v, str) and re.fullmatch(r"[0-9a-f]{1536}", v)
        for k, v in thumbs.items()), "Check effect previews")
    players = c.get("players", [])
    require(isinstance(players, list) and all(isinstance(x, str) and
            re.fullmatch(r"media_player[.][a-z0-9_]+", x) for x in players), "Check music players")
    require(not c.get("music") or c.get("engine", "Mic") == "Mic" or players, "Select a media player")
    require(number(c.get("musicSeconds", 20), 1, 86400), "Visualizer duration must be 1–86400 seconds")
    require(c.get("interval", "Slot") in ("Slot", "Cycle"), "Choose a visualizer interval")
    for option in ("music", "musicOnly"):
        require(isinstance(c.get(option, False), bool), "Check music options")
    require(isinstance(c.get("notifications", []), list), "Check notifications")
    for rule in c.get("notifications", []):
        validate_notice(rule)
    require(not c.get("weatherEntity") or re.fullmatch(r"weather\.[a-z0-9_]+",c["weatherEntity"]), "Select a weather entity")
    for entity in alerts(c):
        require(re.fullmatch(r"binary_sensor\.[a-z0-9_]+",entity), "Select a binary sensor")
    require(
        c["mode"] in ["Rotation", "Clock only", "Data only"]
        and c["style"] in ["Fixed", "Scroll"],
        "Invalid display mode",
    )
    require(
        all(number(c[k], 1, 100) for k in ["day", "night"])
        and all(number(c[k], 0, 23) for k in ["start", "end"]),
        "Check brightness and hours",
    )
    require(isinstance(c["slots"], list) and c["slots"], "Keep at least one slot")
    cities = set()
    for city in c["cities"]:
        require(
            -90 <= float(city["lat"]) <= 90
            and -180 <= float(city["lon"]) <= 180
            and city["id"].isdigit()
            and city["name"],
            "Invalid city",
        )
        require(
            re.fullmatch("[A-Za-z0-9]{0,3}", city.get("code", "")),
            "City code must have up to three letters or digits",
        )
        ZoneInfo(city["zone"])
        cities.add(city["id"])
    require(number(c.get("fixedBrightness", 0), 0, 100)
            and number(c.get("changeAfter", 0), 0, 1440)
            and number(c.get("changeTo", 10), 1, 100),
            "Use 0–100 for fixed brightness, 0–1440 minutes and 1–100 for the target")
    for s in c["slots"]:
        if s["kind"] == "Power off":
            require(number(s.get("offMinutes"), 0, 1440), "Display off requires 0–1440 minutes")
            continue
        require(
            s["kind"] in ["Clock", "World clock", "Entities", "Transfer speed", "Sound level", "Effect", "Countdown", "Weather"]
            and s["style"] in ["Default", "Fixed", "Scroll"]
            and number(s["duration"], 1, 600),
            "Check slot type and duration (1–600 seconds)",
        )
        if s["kind"] in ("Clock", "World clock"):
            require(s.get("layout", "Single row") in ("Single row", "Stacked"), "Check clock layout")
            require(isinstance(s.get("seconds", False), bool), "Check seconds setting")
            require(s.get("colorMode", "Single") in ("Single", "Separate"), "Check clock color mode")
            for key in ("color", "hourColor", "minuteColor", "secondColor"):
                shade = s.get(key, s["color"])
                require(isinstance(shade, str) and re.fullmatch(r"#[a-fA-F0-9]{6}", shade), "Check clock color")
            if s.get("faceVersion")==1 or (s.get("seconds") and s.get("layout","Single row")=="Single row"):
                extra=s.get("corner","None")
                require(extra in ("None","Weather","Days"),"Choose a lower-left tile")
                if extra=="Days":
                    require(s.get("target"),"Choose a countdown date")
                    datetime.strptime(s["target"],"%Y-%m-%d")
                if extra=="Weather" and s["kind"]=="Clock":
                    require(s.get("weatherPlace","home") in cities|{"home","phone","ip"},"Choose a weather location")
                    if s.get("weatherPlace")=="phone":
                        require(s.get("tracker","").startswith(("person.","device_tracker.")),"Choose a GPS tracker")
                        require(s.get("fallback","skip") in cities|{"home","ip","skip"},"Choose a backup location")
            if s["kind"] == "World clock":
                require(s["place"] in cities, "Choose a city for the world clock")
        if s["kind"] == "Effect":
            require(isinstance(s.get("liveMic", False), bool), "Check slot microphone")
            require(s.get("family", "Studio") in ("Native", "Studio"), "Choose the effect source")
            if s.get("family") == "Native":
                require(number(s.get("visual"), 0, 11), "Choose Pixoo effect 1–12")
                require(not s.get("liveMic"), "Turn off the panel microphone for native effects")
            else:
                require(number(s.get("motion"), 0, len(EFFECTS)-1), "Choose an effect")
        if s["kind"] == "Sound level":
            validate_sound_schedule(s)
        if s["kind"] == "Transfer speed":
            require(s.get("unit") in UNITS, "Choose a transfer speed unit")
            require(isinstance(s.get("hideIdle", True), bool), "Check idle setting")
            for key in ("a", "b"):
                if key == "a" or s.get(key):
                    require(re.fullmatch(r"[a-z0-9_]+[.][a-z0-9_]+", s.get(key, "")), "Choose a speed sensor")
                    state = hass.states.get(s[key])
                    require(state is not None or s[key].startswith("sensor."), "Choose a transfer rate entity")
                    if state and state.state not in ("unknown", "unavailable"):
                        attrs = state.attributes
                        require(factor(attrs.get("unit_of_measurement")) or
                                (attrs.get("device_class") == "data_rate" and factor(s.get(key+"InputUnit"))),
                                "Select a transfer rate and its input unit")
                code = s.get(key+"Code", "")
                require(isinstance(code, str) and re.fullmatch(r"[A-Za-z0-9]{0,3}", code),
                        "Use up to three letters or digits for each speed code")
                require(s.get(key+"Direction", "None") in ("None", "Download", "Upload"),
                        "Choose a speed direction")
        if s["kind"] == "Entities":
            require(s["a"], "Choose a primary entity")
            for k in ("a", "b"):
                require(s.get(k + "Temp", "Original") in ("Original", "°C", "°F"), "Choose a temperature unit")
                require(s.get(k + "Storage", "Original") in (*SCALES, "Original"), "Choose a storage unit")
                eid = s.get(k)
                if eid:
                    require(
                        re.fullmatch(r"[a-z0-9_]+\.[a-z0-9_]+", eid),
                        "Invalid entity ID",
                    )
        if s["kind"] == "Countdown":
            shade = s.get("countdownColor", "#00d2ff")
            require(isinstance(shade, str) and re.fullmatch(r"#[a-fA-F0-9]{6}", shade),
                    "Choose a valid countdown color")
            require(
                clean(s.get("name", "")) or s.get("image"),
                "Enter a description or add an image",
            )
            if s.get("image"):
                require(
                    re.fullmatch(r"[a-fA-F0-9]{960}", s["image"]),
                    "Invalid countdown image",
                )
            countdown(s, hass.config.time_zone, time.time())
        if s["kind"] == "Weather":
            require(s.get("tempUnit", "°C") in ("°C", "°F"), "Choose a temperature unit")
            require(
                re.fullmatch("[A-Za-z0-9]{0,3}", s.get("code", "")),
                "Use up to three letters or digits",
            )
            require(
                s["day"] in ["Now", "Today", "Tomorrow", "Both", "All"]
                and s["place"] in cities | {"home", "phone", "ip"},
                "Choose a location and day",
            )
            require(
                s.get("fallback", "skip") in cities | {"home", "ip", "skip"},
                "Choose a valid backup location",
            )
            if s["place"] == "phone":
                require(
                    s.get("tracker", "").startswith(("person.", "device_tracker.")),
                    "Choose a location entity",
                )


async def get(hass, url, params):
    async with asyncio.timeout(9):
        async with async_get_clientsession(hass).get(url, params=params) as res:
            res.raise_for_status()
            return await res.json()


class Studio:
    def __init__(self, hass):
        self.h = hass
        self.store = Store(hass, 1, DOMAIN)
        self.wake = asyncio.Event()
        self.lock = asyncio.Lock()
        self.cache = {}
        self.ip_cache = None
        self.status = "Idle"
        self.error = ""
        self.cursor = 0

        self.light = None
        self.failed_action = ""
        self.pending = {}
        self.alarm = 0
        self.reconnect = False
        self.reset_timers()

    def reset_timers(self):
        self.sound_due = None
        self.sound_seen = {}
        self.pending.clear()
        self.recent = {}
        self.last_notice = None
        self.music_due = True
        self.visualizing = False
        self.music_failed = False
        self.effect_test = None
        self.mic_owner = None
        self.mic_at = 0
        self.mic_level = 0
        self.protected = False
        self.started = time.monotonic()
        self.off_at = None
        self.changed = False

    def notice_time(self):
        return datetime.now(ZoneInfo(self.h.config.time_zone)).strftime("%H:%M")

    @callback
    def notify_change(self, event):
        if not self.c["active"] or self.c.get("sleeping"):
            return
        old, new = event.data.get("old_state"), event.data.get("new_state")
        if not old or not new:
            return
        for index, rule in enumerate(self.c.get("notifications", [])):
            if not rule["enabled"] or rule["source"] != event.data["entity_id"]:
                continue
            door = rule["trigger"] == "Doorbell"
            hit = rang(rule, old, new) if door else matches(rule, old.state, new.state)
            if hit and not muted(rule, self.notice_time()):
                # Keep only the latest occurrence per rule, never the message body.
                self.pending[index] = (rule, time.monotonic())
                self.recent[index] = self.pending[index][1]
                if rule["priority"]:
                    self.wake.set()

    async def power_off(self, c):
        async with self.lock:
            if self.c is c and not c.get("sleeping"):
                await self.send("off")
                c["sleeping"] = True
                self.light = None
                self.status = "Display off"
                self.error = ""
                await self.store.async_save(c)
        return 3600

    async def wait(self, seconds):
        """Keep the original slot deadline when brightness changes."""
        end = time.monotonic() + seconds
        while not self.wake.is_set():
            c = self.c
            now = time.monotonic()
            deadline = end
            if c["active"] and not c.get("sleeping"):
                if self.sound_due is not None and not self.protected:
                    if now >= self.sound_due:
                        self.wake.set()
                        return
                    deadline = min(deadline, self.sound_due)
                if self.off_at is not None:
                    if now >= self.off_at:
                        self.wake.set()
                        return
                    deadline = min(deadline, self.off_at)
                if c.get("changeAfter") and not self.changed:
                    change = self.started + c["changeAfter"] * 60
                    if now >= change:
                        await self.apply_light(c)
                        continue
                    deadline = min(deadline, change)
            if now >= end:
                raise TimeoutError
            try:
                await asyncio.wait_for(self.wake.wait(), deadline - now)
            except TimeoutError:
                continue

    async def forecast(self, s, c, icon_only=False):
        place = s["place"]
        if place == "phone":
            t = self.h.states.get(s["tracker"])
            if (
                t
                and t.state not in ("unknown", "unavailable")
                and t.attributes.get("latitude") is not None
                and t.attributes.get("longitude") is not None
            ):
                lat, lon, name = (
                    t.attributes["latitude"],
                    t.attributes["longitude"],
                    "Here",
                )
                code = "GPS"
            else:
                place = s.get("fallback", "skip")
        if place == "skip":
            raise ValueError("GPS unavailable. Choose a fallback location.")
        if place == "home":
            return await local_weather(self, s, c, icon_only)
        require(c.get("external") is True, "External weather is disabled. Choose a Home Assistant weather entity.")
        if place == "ip":
            if not self.ip_cache or time.monotonic() - self.ip_cache[0] >= 21600:
                ip = await get(self.h, "https://get.geojs.io/v1/ip/geo.json", {})
                self.ip_cache = (
                    time.monotonic(),
                    float(ip["latitude"]),
                    float(ip["longitude"]),
                    ip.get("city") or "Local",
                )
            _, lat, lon, name = self.ip_cache
            code = city_code({"name": name})
        elif place != "phone":
            city = next(x for x in c["cities"] if x["id"] == place)
            lat, lon, name = city["lat"], city["lon"], city["name"]
            code = city_code(city)
        s = {**s, "resolved": s.get("code") or code}
        key = (round(float(lat), 2), round(float(lon), 2))
        now = time.monotonic()
        self.cache = {k: v for k, v in self.cache.items() if now - v[0] < 1800}
        if key not in self.cache:
            resp = await get(
                self.h,
                "https://api.open-meteo.com/v1/forecast",
                dict(
                    latitude=key[0],
                    longitude=key[1],
                    timezone="auto",
                    forecast_days=3,
                    current="weather_code,wind_speed_10m,is_day",
                    daily="weather_code,temperature_2m_min,temperature_2m_max,wind_speed_10m_max",
                ),
            )
            self.cache[key] = (now, resp)
        resp = self.cache[key][1]
        if icon_only:
            cur=resp["current"]
            icon=condition(cur["weather_code"],cur["wind_speed_10m"])
            return "Night" if icon=="Clear" and cur.get("is_day")==0 else icon
        zone = await self.h.async_add_executor_job(ZoneInfo, resp["timezone"])
        rows = weather(resp, datetime.now(zone).date(), s, name)
        require(rows, "Forecast unavailable")
        return rows

    def entities(self, s):
        rows = []
        words = []
        for k in ("a", "b"):
            eid = s.get(k)
            if not eid:
                continue
            label = clean(s.get(k + "Label") or "").upper()[:15]
            state = self.h.states.get(eid)
            if not state or state.state in ("unknown", "unavailable"):
                rows.append(row(label, "--"))
                continue
            val = state.state
            raw_unit = state.attributes.get("unit_of_measurement") or ""
            unit = clean(raw_unit)
            target_temp = s.get(k + "Temp", "Original")
            source = temperature_unit(raw_unit, state.attributes.get("device_class"))
            if source or target_temp != "Original":
                chosen = source if target_temp == "Original" else target_temp
                val = temperature(val, source, chosen)
                if val is None:
                    rows.append("--")
                    continue
                digits = fmt(val)
                words.append((label + " " + digits + chosen).strip())
                if len(digits.replace(".", "")) > 3:
                    digits = str(round(val))
                if len(digits) > 3 and "." not in digits:
                    rows.append(("LOW" if val < 0 else " HI") + chosen)
                else:
                    width = len(digits.replace(".", ""))
                    prefix = label[:1] if width < 3 else ""
                    rows.append(prefix + digits.rjust(3-len(prefix)+int("." in digits)) + chosen)
                continue
            target_unit = s.get(k + "Storage", "Original")
            if target_unit != "Original":
                digits = storage_value(val, unit, target_unit)
                if digits is None:
                    rows.append("--")
                    continue
                # Preserve compact decimals, including a leading zero.
                width = len(digits.replace(".", ""))
                prefix = label[:1] if width < 4 else ""
                rows.append(prefix + digits.rjust(4 - len(prefix) + int("." in digits)))
                words.append((label + " " + digits + " " + target_unit).strip())
                continue
            rows.append(row(label, val))
            words.append((label + " " + fmt(val) + unit).strip())
        return (rows, " / ".join(words)) if words else None

    async def send(self, mode, **kw):
        device = kw.pop("device", None) or target(self.h, self.c)
        try:
            await self.h.services.async_call(
                "divoom", mode, {"device": device, **kw}, blocking=True
            )
        except Exception:
            self.failed_action = mode
            self.reconnect = True
            raise

    async def restore_connection(self, c):
        """Run in the rotation worker so frames cannot overlap reconnection."""
        self.status = "Reconnecting to Pixoo"
        try:
            await self.send("disconnect")
        except Exception:
            # A device that was physically switched off may already be gone.
            LOG.debug("No previous Divoom connection to close")
        for mode in ("connect", "on"):
            if self.c is not c:
                return
            await self.send(mode)
        if self.c is c:
            self.reconnect = False
            self.failed_action = ""
            self.light = None
            self.error = ""

    async def run(self):
        while True:
            self.wake.clear()
            delay = 10
            try:
                if self.c.get("sleeping"):
                    self.status = "Display off"
                    delay = 3600
                elif self.c["active"]:
                    if self.reconnect:
                        await self.restore_connection(self.c)
                        if self.wake.is_set():
                            continue
                    delay = await self.step(self.c)
                else:
                    self.status = "Paused"
                    self.light = None
                    delay = 3600
                try:
                    await self.wait(delay)
                except TimeoutError:
                    pass
            except Exception as exc:
                self.light = None
                self.error = (
                    str(exc)[:155]
                    if isinstance(exc, ValueError)
                    else type(exc).__name__ + " · Check Divoom or weather connectivity"
                )
                self.status = "Bluetooth retry in 10s" if self.reconnect else "Retrying"
                if self.reconnect and self.failed_action:
                    self.error = f"divoom.{self.failed_action} · {type(exc).__name__}"
                LOG.debug("Pixoo cycle failed (%s)", type(exc).__name__)
                try:
                    await asyncio.wait_for(self.wake.wait(), 10)
                except TimeoutError:
                    pass

    async def apply_light(self, c):
        hour = datetime.now(ZoneInfo(self.h.config.time_zone)).hour
        a, b = c["start"], c["end"]
        brightness = (
            c["day"]
            if (a <= hour < b if a < b else hour >= a or hour < b)
            else c["night"]
        )
        brightness = c.get("fixedBrightness") or brightness
        changed = bool(c.get("changeAfter") and time.monotonic() >= self.started + 60 * c["changeAfter"])
        if changed:
            brightness = c.get("changeTo", 10)
        if self.light != brightness:
            await self.send("brightness", brightness=brightness)
            self.light = brightness
        if self.c is c:
            self.changed = changed

    async def scroll_pass(self, frames, duration, interval):
        """Never skip a column. Hold the final view for any unused slot time."""
        end = None
        for index, packet in enumerate(frames):
            if self.wake.is_set():
                return .01
            started = time.monotonic()
            await self.send("raw", raw=packet)
            if end is None:
                end = time.monotonic() + duration
            try:
                await self.wait(.45 if index == 0 else max(.02, interval - (time.monotonic()-started)))
            except TimeoutError:
                pass
        if self.wake.is_set() or end is None:
            return .01
        return max(.55, end - time.monotonic())

    async def scroll_text(self, text, duration, rgb=None):
        return await self.scroll_pass(marquee(text, rgb or [0,225,255]), duration, .1)

    async def scroll_frame(self, packet, duration):
        frames = (shift_frame(packet() if callable(packet) else packet, offset)
                  for offset in range(19))
        return await self.scroll_pass(frames, duration, .2)

    def sound_schedule(self, c):
        self.sound_due = None
        active = {}
        if c["mode"] == "Clock only":
            return active
        for index, slot in enumerate(c["slots"]):
            if (not slot["enabled"] or slot["kind"] != "Sound level"
                    or slot.get("schedule", "Always") == "Always"):
                continue
            now = datetime.now(ZoneInfo(self.h.config.time_zone))
            end, upcoming = sound_window(slot, now)
            if upcoming is not None:
                due = time.monotonic() + upcoming - now.timestamp()
                self.sound_due = min(self.sound_due or due, due)
            if end is not None:
                active[index] = end
        return active

    async def show_sound(self, c, slot, until=None):
        duration = slot["duration"]
        if until is not None:
            remaining = until - time.time()
            if remaining <= 0:
                return .01
            duration = remaining if slot.get("continuous") else min(duration, remaining)
        # Keep the original display target even if settings change mid-slot.
        device = target(self.h, c)
        try:
            await self.send("noise", value=True, device=device)
            end = time.monotonic() + duration
            if until is not None:
                end = min(end, time.monotonic() + until - time.time())
            try:
                await self.wait(max(0, end - time.monotonic()))
            except TimeoutError:
                pass
        finally:
            await self.send("noise", value=False, device=device)
        return .01

    async def show_rate(self, slot, style, value):
        end = None
        previous = None
        while not self.wake.is_set() and value is not None:
            packet, text = transfer_frame(value, slot)
            if text != previous:
                if style == "Scroll":
                    return await self.scroll_text(text, slot["duration"])
                await self.send("raw", raw=packet)
                if end is None:
                    end = time.monotonic() + slot["duration"]
                previous = text
            remaining = end - time.monotonic()
            if remaining <= 1:
                return max(.01, remaining)
            try:
                await self.wait(1)
            except TimeoutError:
                pass
            value = readings(self.h.states, slot)
        return .01

    async def ring_animation(self, rule, state, scroll):
        interval = {"Slow": 1.0, "Normal": .75, "Fast": .5}[rule.get("ringSpeed", "Normal")]
        modes = [rule.get(part+"Effect", "Steady") for part in ("text", "icon")]
        phases = 4 if "Both" in modes else 2
        packets = [ring_frame(rule, state, i) for i in range(phases)]
        # Advance only after a successful transfer. A slow link stretches the pass.
        offset = 0
        phase = 0
        last = None
        start = None
        while not self.wake.is_set():
            packet = shift_frame(packets[phase % phases], offset)
            if packet != last:
                await self.send("raw", raw=packet)
                last = packet
            now = time.monotonic()
            if start is None:
                start = now
                end = start + max(rule["duration"], phases * interval)
                next_phase = start + interval
                next_column = start + .45
            moving = scroll and offset < 18
            if now >= end and not moving and phase >= phases - 1:
                break
            deadline = min(next_phase, next_column) if moving else next_phase
            if not moving and phase >= phases - 1:
                deadline = min(deadline, end)
            try:
                await self.wait(max(.01, deadline - now))
            except TimeoutError:
                pass
            now = time.monotonic()
            if now >= end and not moving and phase >= phases - 1:
                break
            if now >= next_phase:
                phase += 1
                next_phase = now + interval
            if moving and now >= next_column:
                offset += 1
                next_column = now + .2
        if self.wake.is_set():
            return .01
        # Always finish with both the original icon and message visible.
        if last != packets[0]:
            await self.send("raw", raw=packets[0])
            return .5
        return .01

    async def show_notice(self, c, key, rule, entity):
        self.last_notice = key
        self.status = "Test notification" if key == -1 else f"Notification {key+1}"
        style = rule.get("style", "Fixed")
        scroll = (c["style"] if style == "Default" else style) == "Scroll"
        if rule["trigger"] == "Doorbell" and any(
            rule.get(part+"Effect", "Steady") != "Steady" for part in ("text", "icon")
        ):
            return await self.ring_animation(rule, entity.state, scroll)
        packet = notice_frame(rule, entity.state)
        if scroll:
            return await self.scroll_frame(packet, rule["duration"])
        await self.send("raw", raw=packet)
        return rule["duration"]

    def live_level(self):
        if self.mic_owner is not None and time.monotonic() - self.mic_at < 1.5:
            return self.mic_level
        self.mic_owner = None
        return None

    async def play_motion(self, effect, duration, config, live=False):
        colors = config.get("palettes", {}).get(str(effect))
        fps = 8 if effect == KITT else 5
        start = time.monotonic()
        end = start + duration
        tick = 0
        while not self.wake.is_set() and time.monotonic() < end:
            sound = self.live_level() if live else None
            if live and sound is None:
                self.status = "Waiting for panel microphone"
                return .01
            await self.send("raw", raw=motion_frame(effect, tick, colors, sound))
            if tick == 0:
                start = time.monotonic()
                end = start + duration
            deadline = min(end, start + (tick + 1) / fps)
            try:
                await self.wait(max(0, deadline - time.monotonic()))
            except TimeoutError:
                pass
            tick = max(tick + 1, int((time.monotonic() - start) * fps))
        return .01

    async def visualize(self, c):
        self.music_due = False
        self.visualizing = True
        self.last_notice = None
        if effect_family(c) == "Studio":
            effect = c.get("motion", 0)
            self.status = "Studio · " + EFFECTS[effect][0]
            return await self.play_motion(effect, c.get("musicSeconds", 20), c, c.get("liveMic", False))
        try:
            await self.send("visualization", number=c.get("visual", 2))
        except Exception:
            self.visualizing = False
            self.music_failed = True
            self.error = "Visualizer unavailable. Check the effect number and save."
            return 0
        self.status = "Music visualizer"
        return c.get("musicSeconds", 20)

    async def step(self, c):
        self.visualizing = False
        self.protected = False
        if self.off_at is not None and time.monotonic() >= self.off_at:
            return await self.power_off(c)
        await self.apply_light(c)
        if self.wake.is_set() or self.c is not c:
            return 0
        # A ringing doorbell interrupts even a repeating status alert.
        for key, (rule, received) in list(self.pending.items()):
            if rule["trigger"] != "Doorbell" or not rule["priority"]:
                continue
            self.pending.pop(key)
            if key != -1 and (muted(rule, self.notice_time()) or time.monotonic() - received > 30):
                continue
            entity = self.h.states.get(rule["source"])
            if entity is not None:
                self.protected = True
                return await self.show_notice(c, key, rule, entity)
        warnings = [
            v
            for k, v in alerts(c).items()
            if self.h.states.is_state(k, "on")
        ]
        if c["alerts"] and warnings:
            self.protected = True
            code = warnings[self.alarm % len(warnings)]
            self.alarm += 1
            await self.send("raw", raw=frame(["ALRT", code], True))
            self.status = "Alert · " + code
            return 8
        while self.pending:
            key = next((k for k, (r, _) in self.pending.items() if k == -1 or r["priority"]),
                       next(iter(self.pending)))
            rule, received = self.pending.pop(key)
            if key != -1 and (muted(rule, self.notice_time()) or time.monotonic() - received > 600):
                continue
            entity = self.h.states.get(rule["source"])
            if not entity or entity.state in ("unknown", "unavailable"):
                continue
            self.protected = True
            return await self.show_notice(c, key, rule, entity)
        if self.effect_test is not None:
            test, self.effect_test = self.effect_test, None
            self.protected = True
            return await self.visualize(test)
        slots = c["slots"]
        windows = self.sound_schedule(c)
        for index, until in windows.items():
            slot = slots[index]
            continuous = slot.get("continuous", False)
            if continuous or self.sound_seen.get(index) != until:
                self.sound_seen[index] = until
                if not continuous:
                    self.cursor = index + 1
                self.status = f"Slot {index+1} · Sound level"
                return await self.show_sound(c, slot, until)
        rules = c.get("notifications", []) if c["mode"] == "Rotation" else []
        size = len(slots) + len(rules)
        music = not self.music_failed and playing(self.h, c)
        if music and effect_family(c) == "Studio" and c.get("liveMic") and self.live_level() is None:
            music = False
        every_slot = c.get("interval", "Slot") == "Slot"
        if music and self.music_due and every_slot:
            return await self.visualize(c)
        for _ in range(size):
            idx = self.cursor % size
            if idx == 0:
                if not self.music_failed:
                    self.error = ""
                if music and self.music_due:
                    return await self.visualize(c)
            self.cursor = idx + 1
            if idx >= len(slots):
                key = idx - len(slots)
                rule = rules[key]
                if not rule["enabled"] or muted(rule, self.notice_time()):
                    continue
                entity = self.h.states.get(rule["source"])
                if not entity or entity.state in ("unknown", "unavailable"):
                    continue
                if key == self.last_notice or not in_rotation(rule, entity.state, self.recent.get(key)):
                    continue
                self.music_due = True
                return await self.show_notice(c, key, rule, entity)
            s = slots[idx]
            kind = s["kind"]
            if kind == "Power off":
                if self.c is not c:
                    return 0
                if s["enabled"] and c["mode"] == "Rotation":
                    due = time.monotonic() + s["offMinutes"] * 60
                    if self.off_at is None or due < self.off_at:
                        self.off_at = due
                    if not s["offMinutes"]:
                        return await self.power_off(c)
                continue
            isclock = kind in ("Clock", "World clock")
            if (
                not s["enabled"]
                or (c["mode"] == "Clock only" and not isclock)
                or (isclock and c["mode"] == "Data only")
            ):
                continue
            if kind == "Sound level" and s.get("schedule", "Always") != "Always" and idx not in windows:
                continue
            if kind == "Effect" and s.get("liveMic") and self.live_level() is None:
                continue
            if kind == "Transfer speed":
                value = readings(self.h.states, s)
                if value is None:
                    continue
            self.music_due = True
            self.last_notice = None
            style = c["style"] if s["style"] == "Default" else s["style"]
            duration = s["duration"]
            self.status = f"Slot {idx+1} · {kind}"
            if kind == "Effect":
                if s.get("family") == "Native":
                    self.status += f" · Pixoo microphone {s['visual'] + 1}"
                    await self.send("visualization", number=s["visual"])
                    return duration
                self.status += " · " + EFFECTS[s["motion"]][0]
                return await self.play_motion(s["motion"], duration, c, s.get("liveMic", False))
            if kind == "Sound level":
                return await self.show_sound(c, s, windows.get(idx))
            if kind == "Transfer speed":
                return await self.show_rate(s, style, value)
            if isclock:
                city = (
                    next((x for x in c["cities"] if x["id"] == s.get("place")), None)
                    if kind == "World clock"
                    else None
                )
                zone = await self.h.async_add_executor_job(
                    ZoneInfo, city["zone"] if city else self.h.config.time_zone
                )
                title = s.get("tag", "").strip()
                seconds = s.get("seconds", False)
                layout = s.get("layout", "Single row")
                extra=s.get("corner","None") if s.get("faceVersion")==1 or (seconds and layout=="Single row") else "None"
                corner=None
                if extra=="Weather":
                    loc=s["place"] if city else s.get("weatherPlace","home")
                    try:
                        corner=await self.forecast({**s,"place":loc},c,icon_only=True)
                    except Exception:
                        corner="Unknown"
                        self.error=f"Slot {idx+1} · Weather unavailable"
                interval = 1 if seconds else 60
                until = None
                separate = s.get("colorMode") == "Separate"
                colors = [s.get(key, s["color"]) if separate else s["color"]
                          for key in ("hourColor", "minuteColor", "secondColor")]

                def picture():
                    dt = datetime.now(zone)
                    tile = corner
                    if extra == "Days":
                        tile = max(0, (datetime.strptime(s["target"], "%Y-%m-%d").date() - dt.date()).days)
                    return clock_picture(dt, title, colors[0], layout, seconds, tile, colors[1], colors[2])

                if style == "Scroll":
                    return await self.scroll_frame(picture, duration)
                while not self.wake.is_set():
                    await self.send("raw", raw=picture())
                    if until is None:
                        until = time.monotonic() + duration
                    # Synchronize to wall time, skipping missed ticks if Bluetooth is slow.
                    remaining = until - time.monotonic()
                    tick = interval - time.time() % interval
                    if remaining <= tick:
                        return max(0.01, remaining)
                    try:
                        await self.wait(tick)
                    except TimeoutError:
                        pass
                return 0.01
            if kind == "Weather":
                try:
                    items = await self.forecast(s, c)
                except Exception as exc:
                    self.error = f"Slot {idx+1}: " + (
                        str(exc)
                        if isinstance(exc, ValueError)
                        else "Weather unavailable"
                    )
                    continue
                if self.wake.is_set():
                    return 1
                per_view = max(1, duration / max(1, len(items)))
                for n, (packet, description) in enumerate(items):
                    self.status = f"Slot {idx+1} · {description}"
                    if style == "Scroll":
                        delay = await self.scroll_frame(packet, per_view)
                    else:
                        await self.send("raw", raw=packet)
                        delay = per_view
                    if n == len(items)-1:
                        return delay
                    try:
                        await self.wait(delay)
                    except TimeoutError:
                        pass
                    if self.wake.is_set():
                        return .01
                return .01
            if kind == "Countdown":
                shade = s.get("countdownColor")
                rgb = list(bytes.fromhex(shade[1:])) if shade else None
                until = None
                last = None
                while not self.wake.is_set():
                    rows, text = countdown(s, self.h.config.time_zone, time.time())
                    if style == "Scroll":
                        if not clean(s.get("name", "")):
                            text = (clean(s.get("tag", "")) + text).lstrip(" -")
                        return await self.scroll_text(text, duration, rgb)
                    if rows != last:
                        packet = (image_countdown(s["image"], rows[1], rgb)
                                  if s.get("image") else frame(rows, value_rgb=rgb))
                        await self.send("raw", raw=packet)
                        if until is None:
                            until = time.monotonic() + duration
                        last = rows
                    remaining = until - time.monotonic()
                    if remaining <= 1:
                        return max(.01, remaining)
                    try:
                        await self.wait(1)
                    except TimeoutError:
                        pass
                return .01
            item = self.entities(s)
            if not item:
                continue
            rows, text = item
            if style == "Scroll":
                return await self.scroll_text(text, duration)
            await self.send("raw", raw=frame(rows))
            return duration
        self.music_due = True
        self.last_notice = None
        await self.send("clock", clock=0)
        self.status = "Clock · fallback"
        return 30


def queue_test(hass, studio, payload):
    require(studio.c["active"] and not studio.c.get("sleeping"),
            "Use Save & resume before testing")
    validate_notice(payload)
    state = hass.states.get(payload["source"])
    require(state and (payload["trigger"] == "Doorbell" or state.state not in ("unknown", "unavailable")), "Source unavailable")
    studio.pending[-1] = (payload, time.monotonic())
    studio.wake.set()
    return True


@ws.websocket_command({"type": "pixoo_studio/test_notification", "payload": dict})
@ws.require_admin
@ws.async_response
async def test_notification(hass, connection, msg):
    studio = hass.data.get(DOMAIN)
    if not getattr(studio, "enabled", False):
        connection.send_error(msg["id"], "inactive", "Enable Pixoo Studio first.")
        return
    try:
        result = queue_test(hass, studio, msg["payload"])
    except (ValueError, KeyError, TypeError, AttributeError) as err:
        message = str(err) if isinstance(err, ValueError) else "Check notification settings."
        connection.send_error(msg["id"], "pixoo_error", message)
        return
    connection.send_result(msg["id"], result)


@ws.websocket_command({"type": "pixoo_studio/manage", "op": str, "payload": dict})
@ws.require_admin
@ws.async_response
async def manage(hass, connection, msg):
    studio = hass.data.get(DOMAIN)
    if not getattr(studio, "enabled", False):
        connection.send_error(msg["id"], "inactive", "Enable Pixoo Studio first.")
        return
    op = msg["op"]
    payload = msg["payload"]
    try:
        if op == "devices":
            result = devices(hass)
        elif op == "mic_level":
            level = payload.get("level")
            require(number(level, 0, 100), "Invalid microphone level")
            fresh = studio.live_level() is None
            require(fresh or studio.mic_owner is connection, "Another panel is using the microphone")
            studio.mic_owner = connection
            studio.mic_at = time.monotonic()
            studio.mic_level = level / 100
            if fresh and studio.c.get("liveMic") and effect_family(studio.c) == "Studio" and playing(hass, studio.c):
                studio.music_due = True
                if not studio.protected:
                    studio.wake.set()
            if fresh and studio.status == "Clock · fallback" and any(
                s.get("enabled") and s.get("kind") == "Effect" and s.get("liveMic")
                for s in studio.c.get("slots", [])
            ):
                studio.wake.set()
            result = True
        elif op == "mic_stop":
            if studio.mic_owner is connection:
                studio.mic_owner = None
                studio.mic_level = 0
            result = True
        elif op == "test_effect":
            require(studio.c["active"] and not studio.c.get("sleeping"), "Use Save & resume first")
            validate_effect(payload)
            if effect_family(payload) == "Studio" and payload.get("liveMic"):
                require(studio.live_level() is not None, "Start the panel microphone first")
            studio.effect_test = dict(liveMic=payload.get("liveMic", False), family=effect_family(payload), engine=payload.get("engine", "Mic"), visual=payload.get("visual", 2),
                                      motion=payload.get("motion", 0), palettes=payload.get("palettes", {}), musicSeconds=5)
            studio.wake.set()
            result = True
        elif op == "test_notice":
            result = queue_test(hass, studio, payload)
        elif op == "ip":
            require(studio.c.get("external") is True, "Enable external lookups and save first")
            ip = await get(hass, "https://get.geojs.io/v1/ip/geo.json", {})
            result = {k:ip.get(k) for k in ("city","country","region","timezone","latitude","longitude")}
        elif op == "search":
            require(studio.c.get("external") is True, "Enable external lookups and save first")
            q = payload["q"].strip()
            require(2 <= len(q) <= 90, "Enter a city name")
            data = await get(
                hass,
                "https://geocoding-api.open-meteo.com/v1/search",
                dict(name=q, count=10, language="en"),
            )
            result = [
                dict(
                    id=str(x["id"]),
                    zone=x.get("timezone") or "UTC",
                    name=x["name"],
                    region=", ".join(filter(None, [x.get("admin1"), x.get("country")])),
                    lat=x["latitude"],
                    lon=x["longitude"],
                )
                for x in data.get("results", [])
                if x.get("timezone")
            ]
        elif op in ("save", "resume", "reconnect"):
            async with studio.lock:
                require(
                    payload["rev"] == studio.c["rev"],
                    "Changed in another tab. Reload before saving.",
                )
                if op == "reconnect":
                    payload = dict(studio.c)
                payload["sleeping"] = bool(studio.c.get("sleeping")) and op == "save"
                if op != "save":
                    payload["active"] = True
                if payload.get("active"):
                    target(hass, payload)
                await hass.async_add_executor_job(validate, hass, payload)
                if op != "save" and payload["mode"] == "Rotation":
                    first = next((slot for slot in payload["slots"] if slot["enabled"]), None)
                    require(not first or first["kind"] != "Power off" or first["offMinutes"] > 0,
                            "Move or disable the first immediate Display off slot, then use Save & resume.")
                for slot in payload["slots"]:
                    if slot["kind"] != "Sound level" or slot.get("schedule") != "Timer":
                        continue
                    if slot["enabled"] and not slot.get("timerUntil"):
                        require(payload["active"] and not payload["sleeping"] and payload["mode"] != "Clock only",
                                "Use Save & resume in Rotation or Data only mode")
                        slot["timerUntil"] = int(time.time()) + slot["limitMinutes"] * 60
                payload["rev"] += 1
                await studio.store.async_save(payload)
                studio.cache.clear()
                studio.ip_cache = None
                studio.reconnect = op != "save" or (studio.reconnect and payload.get("displayId") == studio.c.get("displayId"))
                if studio.reconnect:
                    studio.status = "Reconnecting to Pixoo"
                studio.c = payload
                studio.light = None
                studio.watch()
                studio.reset_timers()
                studio.cursor = 0
                studio.wake.set()
                result = payload
        elif op == "load":
            result = studio.c
        elif op == "status":
            status = "Display off · Press Reconnect to resume" if studio.c.get("sleeping") else studio.status
            if studio.off_at is not None and not studio.c.get("sleeping"):
                status += f" · Off in {max(0, int(studio.off_at - time.monotonic()))}s"
            result = {"status": status, "error": studio.error}
        else:
            raise ValueError("Unknown command")
        connection.send_result(msg["id"], result)
    except Exception as e:
        connection.send_error(
            msg["id"],
            "pixoo_error",
            (
                str(e)
                if isinstance(e, ValueError)
                else "Check settings or network connectivity."
            ),
        )


from homeassistant import config_entries
from homeassistant.components import panel_custom
from homeassistant.helpers.event import async_track_state_change_event

PANEL = "pixoo-studio"
MODULE = "/pixoo-studio-ui/card.js?v=1.13.0"


async def async_setup(hass, config):
    await hass.http.async_register_static_paths([
        StaticPathConfig("/pixoo-studio-ui", str(Path(__file__).parent / "web"), False)
    ])
    frontend.add_extra_js_url(hass, MODULE)
    ws.async_register_command(hass, manage)
    ws.async_register_command(hass, test_notification)
    if DOMAIN in config and not hass.config_entries.async_entries(DOMAIN):
        hass.async_create_task(hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_IMPORT}, data={}
        ))
    return True


async def async_setup_entry(hass, entry):
    studio = Studio(hass)
    studio.c = await studio.store.async_load() or DEFAULT.copy()
    for slot in studio.c["slots"]:
        if slot.get("kind") == "Entities" and not slot.get("optionalLabels"):
            if (slot.get("aLabel"), slot.get("bLabel")) == ("A", "B"):
                slot["aLabel"] = slot["bLabel"] = ""
            slot["optionalLabels"] = True
    # Do not silently enable a continuously scheduled mic on upgrade.
    if "effectCount" not in studio.c:
        if studio.c.get("engine", "Mic") == "Mic":
            studio.c["music"] = False
        studio.c["effectCount"] = 12
        if not number(studio.c.get("visual", 2), 0, 11):
            studio.c["visual"] = 0
    migrate_effects(studio.c)
    available = devices(hass)
    if not studio.c.get("displayId") and len(available)==1:
        studio.c["displayId"] = next(iter(available))
    if studio.c.get("displayId") not in available:
        studio.c["active"] = False
    await hass.async_add_executor_job(ZoneInfo, hass.config.time_zone)
    await panel_custom.async_register_panel(
        hass, webcomponent_name="pixoo-studio-panel",
        frontend_url_path=PANEL, module_url=MODULE,
        sidebar_title="Pixoo Studio", sidebar_icon="mdi:dots-grid",
        require_admin=True, embed_iframe=False,
    )
    hass.data[DOMAIN] = studio
    studio.enabled = True
    studio.unwatch = None

    @callback
    def alert(event):
        studio.wake.set()

    @callback
    def watch():
        if studio.unwatch:
            studio.unwatch()
            studio.unwatch = None
        ids = set(alerts(studio.c)) if studio.c["alerts"] else set()
        sources = {r["source"] for r in studio.c.get("notifications", []) if r["enabled"]}

        players = set(studio.c.get("players", [])) if studio.c.get("music") and studio.c.get("engine") == "Playback" else set()
        was_playing = playing(hass, studio.c)

        @callback
        def changed(event):
            nonlocal was_playing
            if event.data["entity_id"] in players:
                now = playing(hass, studio.c)
                if now != was_playing:
                    was_playing = now
                    studio.music_due = True
                    studio.music_failed = False
                    if now and studio.c.get("interval", "Slot") == "Cycle":
                        studio.cursor = 0
                    if studio.visualizing or (now and not studio.protected):
                        studio.wake.set()
            if event.data["entity_id"] in ids:
                alert(event)
            if event.data["entity_id"] in sources:
                studio.notify_change(event)

        if ids or sources or players:
            studio.unwatch = async_track_state_change_event(hass, list(ids | sources | players), changed)

    studio.watch = watch
    watch()
    studio.task = entry.async_create_background_task(hass, studio.run(), "Pixoo Studio rotation")
    return True


async def async_unload_entry(hass, entry):
    studio = hass.data[DOMAIN]
    studio.enabled = False
    if studio.unwatch:
        studio.unwatch()
    studio.task.cancel()
    await asyncio.gather(studio.task, return_exceptions=True)
    frontend.async_remove_panel(hass, PANEL)
    return True
