"""Reverse geocoding for the vehicle position.

云端接口只给 lat/lon；官方 App 在手机端用高德 SDK 做了逆地理编码。
这里按「高德 Web 服务 Key → OSM Nominatim → BigDataCloud」依次尝试，
全部失败就退回坐标文本，不影响其它实体。
"""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .mapping import trim_address

_LOGGER = logging.getLogger(__name__)

TIMEOUT = 8
_CACHE: dict[tuple, str] = {}


def _cache_key(lat: float, lon: float, has_key: bool) -> tuple[float, float, bool]:
    return (round(lat, 5), round(lon, 5), has_key)


async def _amap(session, lat: float, lon: float, key: str) -> str | None:
    url = "https://restapi.amap.com/v3/geocode/regeo"
    params = {
        "key": key,
        "location": f"{lon},{lat}",
        "extensions": "base",
        "radius": "200",
        "output": "json",
    }
    async with session.get(url, params=params, timeout=TIMEOUT) as resp:
        payload: dict[str, Any] = await resp.json(content_type=None)
    if str(payload.get("status")) != "1":
        _LOGGER.debug("amap regeo failed: %s", payload.get("info"))
        return None
    regeo = payload.get("regeocode") or {}
    address = regeo.get("formatted_address")
    return str(address).strip() if address else None


async def _nominatim(session, lat: float, lon: float) -> str | None:
    url = "https://nominatim.openstreetmap.org/reverse"
    params = {
        "format": "jsonv2",
        "lat": f"{lat}",
        "lon": f"{lon}",
        "zoom": "18",
        "accept-language": "zh-CN",
    }
    headers = {"User-Agent": "exeed-ha/0.2.9 (Home Assistant integration)"}
    async with session.get(url, params=params, headers=headers, timeout=TIMEOUT) as resp:
        payload = await resp.json(content_type=None)
    if not isinstance(payload, dict) or payload.get("error"):
        return None
    address = payload.get("display_name")
    return str(address).strip() if address else None


async def _bigdatacloud(session, lat: float, lon: float) -> str | None:
    url = "https://api.bigdatacloud.net/data/reverse-geocode-client"
    params = {"latitude": f"{lat}", "longitude": f"{lon}", "localityLanguage": "zh"}
    async with session.get(url, params=params, timeout=TIMEOUT) as resp:
        payload = await resp.json(content_type=None)
    if not isinstance(payload, dict):
        return None
    parts = [
        payload.get("locality"),
        payload.get("city"),
        payload.get("principalSubdivision"),
        payload.get("countryName"),
    ]
    seen: list[str] = []
    for part in parts:
        if part and part not in seen:
            seen.append(str(part))
    return " ".join(seen) if seen else None


async def async_reverse_geocode(
    hass: HomeAssistant,
    lat: Any,
    lon: Any,
    amap_key: str | None = None,
    level: str | None = None,
) -> str | None:
    """Return a human readable address for lat/lon, or None."""
    try:
        lat_f, lon_f = float(lat), float(lon)
    except (TypeError, ValueError):
        return None
    if not (-90 <= lat_f <= 90 and -180 <= lon_f <= 180):
        return None

    key = (round(lat_f, 5), round(lon_f, 5), bool(amap_key), level or "full")
    if key in _CACHE:
        return _CACHE[key]

    session = async_get_clientsession(hass)
    candidates = []
    if amap_key:
        candidates.append(_amap(session, lat_f, lon_f, amap_key))
    candidates.append(_nominatim(session, lat_f, lon_f))
    candidates.append(_bigdatacloud(session, lat_f, lon_f))

    for coro in candidates:
        try:
            address = await coro
        except Exception as err:  # noqa: BLE001 - 地理编码失败不影响主流程
            _LOGGER.debug("reverse geocode error: %s", err)
            continue
        if address:
            address = trim_address(address, level) or address
            _CACHE[key] = address
            return address
    return None
