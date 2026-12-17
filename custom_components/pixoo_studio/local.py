"""Use only the host's own weather integration for the Home location."""
import time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from .display import sky, city_code

ICONS = {
    "clear-night": "Night", "sunny": "Clear", "cloudy": "Overcast",
    "partlycloudy": "Partly cloudy", "fog": "Fog", "hail": "Hail",
    "lightning": "Storm", "lightning-rainy": "Storm", "pouring": "Showers",
    "rainy": "Rain", "snowy": "Snow", "snowy-rainy": "Sleet",
    "windy": "Wind", "windy-variant": "Wind", "exceptional": "Unknown",
}


async def local_weather(studio, slot, config, icon_only):
    hass = studio.h
    entity = config.get("weatherEntity")
    if not entity:
        available = hass.states.async_entity_ids("weather")
        if len(available) != 1:
            raise ValueError("Select a Home Assistant weather entity.")
        entity = next(iter(available))
    state = hass.states.get(entity)
    if not entity.startswith("weather.") or not state or state.state in ("unknown","unavailable"):
        raise ValueError("Home weather unavailable")
    current = ICONS.get(state.state, "Unknown")
    if icon_only:
        return current
    zone = ZoneInfo(hass.config.time_zone)
    today = datetime.now(zone).date()
    stamp = time.monotonic()
    key = (entity, today)
    cache = studio.cache
    if key not in cache or stamp-cache[key][0] >= 1800:
        try:
            response = await hass.services.async_call(
                "weather","get_forecasts",{"type":"daily"},
                target={"entity_id":entity}, blocking=True, return_response=True,
            )
            daily = response[entity]["forecast"]
        except Exception as exc:
            if slot["day"] != "Now":
                raise ValueError("Choose a weather entity supporting daily forecasts.") from exc
            daily = []
        for old in list(cache):
            if stamp-cache[old][0]>=1800:
                cache.pop(old,None)
        cache[key] = (stamp, daily)
    days = {}
    for item in cache[key][1]:
        raw = item.get("datetime")
        if raw:
            dt = datetime.fromisoformat(raw)
            days[dt.astimezone(zone).date() if dt.tzinfo else dt.date()] = item

    def celsius(value):
        if value is None:
            return None
        temp = float(value)
        return (temp-32)*5/9 if state.attributes.get("temperature_unit")=="°F" else temp

    code = slot.get("code") or city_code({"name":hass.config.location_name})
    out=[]
    for offset in {"Now":[-1],"Today":[0],"Tomorrow":[1],"Both":[0,1],"All":[-1,0,1]}[slot["day"]]:
        day = days.get(today+timedelta(days=max(0,offset)),{})
        if not day and offset>=0:
            continue
        icon = current if offset<0 else ICONS.get(day.get("condition"),"Unknown")
        picture = sky("Clear" if icon=="Night" else icon, celsius(day.get("temperature")),
                      celsius(day.get("templow")), code if slot.get("showCode") else "")
        out.append((picture,"Home · "+{-1:"Now",0:"Today",1:"Tomorrow"}[offset]+" · "+icon))
    if not out:
        raise ValueError("Daily forecast unavailable")
    return out
