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
            return self._parse_timestamp()
        try:
            return super().native_value
        except Exception:  # noqa: BLE001
            return None

    def _parse_timestamp(self):
        """云端给的是本地时间字符串（无时区），HA 要求带时区的 datetime。"""
        raw = self._payload.get(self._entity["key"])
        if not raw:
            return None
        from homeassistant.util import dt as dt_util

        value = dt_util.parse_datetime(str(raw).replace(" ", "T"))
        if value is None:
            return None
        if value.tzinfo is None:
            tz = dt_util.get_time_zone(getattr(self.hass.config, "time_zone", None))
            value = value.replace(tzinfo=tz or dt_util.UTC)
        return value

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
