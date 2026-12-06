"""Redacted diagnostics for 星途 EXEED."""
from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN

REDACT_KEYS = {
    "eapp_token", "sdk_token", "sdk_refresh_token", "access_token", "token",
    "vin", "lat", "lon", "mobile", "phone", "telephone", "sign", "userId",
}
# Fields that are safe to expose from the status payload.
KEEP_FIELDS = {
    "electricitySurplus", "oilSurplus", "odometer", "chargingFlag", "doorLock",
    "frontLeftDoor", "frontRightDoor", "backLeftDoor", "backRightDoor",
    "trunkDoor", "hood", "leftFrontTyrekPa", "rightFrontTyrekPa",
    "leftRearTyrekPa", "rightRearTyrekPa", "inCarTemperature", "speedCar",
    "gearState", "bmsState", "systemDatetime",
}


def _redact(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {k: ("**redacted**" if k.lower() in REDACT_KEYS else _redact(v))
                for k, v in obj.items()}
    if isinstance(obj, list):
        return [_redact(v) for v in obj]
    return obj


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    data = hass.data.get(DOMAIN, {}).get(entry.entry_id, {})
    coordinator = data.get("coordinator")
    payload = coordinator.data or {} if coordinator else {}
    if isinstance(payload.get("data"), str):
        import json

        try:
            payload = json.loads(payload["data"])
        except ValueError:
            payload = {}
    status = {k: payload.get(k) for k in KEEP_FIELDS if k in payload}
    return {
        "entry": _redact(dict(entry.data)),
        "options": _redact(dict(entry.options)),
        "status_fields_present": len(payload) if isinstance(payload, dict) else 0,
        "status_sample": status,
    }
