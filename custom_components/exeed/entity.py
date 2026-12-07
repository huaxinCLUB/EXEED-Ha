"""Shared entity base for 星途 EXEED."""
from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ATTR_CONFIRMED, ATTR_RAW_VALUE, DOMAIN
from .mapping import to_state


class ExeedEntity(CoordinatorEntity):
    """Base entity bound to one status field."""

    _attr_has_entity_name = True

    def __init__(self, coordinator, entry, entity: dict, device: DeviceInfo) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._entity = entity
        self._attr_unique_id = f"{entry.entry_id}_{entity['key']}"
        # 第四批高级字段默认禁用：装了不刷屏，需要时在实体设置里手动启用
        self._attr_entity_registry_enabled_default = not entity.get("disabled", False)
        self._attr_name = entity["name"]
        if not entity.get("confirmed", True):
            self._attr_name = entity["name"] + " (待确认)"
        if entity.get("unit"):
            self._attr_native_unit_of_measurement = entity["unit"]
        if entity.get("device_class"):
            self._attr_device_class = entity["device_class"]
        if entity.get("state_class"):
            self._attr_state_class = entity["state_class"]
        if entity.get("extra"):
            self._attr_extra_state_attributes = {ATTR_CONFIRMED: False}
        self._attr_device_info = device

    @property
    def _payload(self) -> dict:
        data = self.coordinator.data or {}
        if isinstance(data, dict) and isinstance(data.get("data"), str):
            import json

            try:
                return json.loads(data["data"])
            except ValueError:
                return {}
        return data if isinstance(data, dict) else {}

    @property
    def available(self) -> bool:
        return super().available and self.native_value is not None

    @property
    def native_value(self):
        state, _attrs = to_state(self._entity, self._payload)
        return state

    @property
    def extra_state_attributes(self) -> dict:
        _state, attrs = to_state(self._entity, self._payload)
        base = dict(self._attr_extra_state_attributes or {})
        base.update(attrs)
        if self._entity.get("extra"):
            base["note"] = self._entity["extra"]
        if self._entity["kind"] == "binary":
            base[ATTR_RAW_VALUE] = attrs.get(ATTR_RAW_VALUE)
        return base
