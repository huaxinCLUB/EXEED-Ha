"""Sensor platform for 星途 EXEED."""
from __future__ import annotations

import logging

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .entity import ExeedEntity
from .mapping import ENTITIES

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    data = hass.data[DOMAIN][entry.entry_id]
    device = data["device_info"]
    entities = [
        ExeedSensor(data["coordinator"], entry, e, device)
        for e in ENTITIES
        if e["kind"] == "sensor"
    ]
    async_add_entities(entities)
    _LOGGER.debug("exeed: 注册 %d 个 sensor 实体", len(entities))


class ExeedSensor(ExeedEntity, SensorEntity):
    """One read-only status field."""

    def __init__(self, coordinator, entry, entity: dict, device) -> None:
        super().__init__(coordinator, entry, entity, device)
        if entity.get("device_class") == "timestamp":
            self._attr_device_class = "timestamp"

    @property
    def native_value(self):
        if self._entity.get("device_class") == "timestamp":
            raw = self._payload.get(self._entity["key"])
            if not raw:
                return None
            from homeassistant.util import dt as dt_util

            return dt_util.parse_datetime(str(raw).replace(" ", "T"))
        return super().native_value

    @property
    def icon(self):
        key = self._entity["key"]
        return {
            "electricitySurplus": "mdi:battery-high",
            "oilSurplus": "mdi:gas-station",
            "odometer": "mdi:counter",
            "chargingFlag": "mdi:ev-station",
            "inCarTemperature": "mdi:thermometer-car",
            "vcuElectricitymileage": "mdi:map-marker-distance",
            "vcuFuelMileage": "mdi:gas-station-outline",
            "systemDatetime": "mdi:clock-outline",
            "gearState": "mdi:car-shift-pattern",
            "speedCar": "mdi:speedometer",
        }.get(key)
