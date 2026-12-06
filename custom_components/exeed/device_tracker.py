"""Device tracker for 星途 EXEED (coordinates only, read-only)."""
from __future__ import annotations

from homeassistant.components.device_tracker.config_entry import TrackerEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    data = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([ExeedTracker(data["coordinator"], entry, data["device_info"])])


class ExeedTracker(TrackerEntity):
    """Vehicle position reported by the cloud."""

    _attr_has_entity_name = True
    _attr_name = "车辆位置"
    _attr_icon = "mdi:car"

    def __init__(self, coordinator, entry, device) -> None:
        self.coordinator = coordinator
        self._attr_unique_id = f"{entry.entry_id}_location"
        self._attr_device_info = device

    @property
    def _payload(self) -> dict:
        import json

        data = self.coordinator.data or {}
        raw = data.get("data")
        if isinstance(raw, str):
            try:
                return json.loads(raw)
            except ValueError:
                return {}
        return data

    @property
    def latitude(self):
        try:
            return float(self._payload.get("lat"))
        except (TypeError, ValueError):
            return None

    @property
    def longitude(self):
        try:
            return float(self._payload.get("lon"))
        except (TypeError, ValueError):
            return None

    @property
    def source_type(self):
        return "gps"
