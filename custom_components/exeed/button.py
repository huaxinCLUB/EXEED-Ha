"""Button platform: pull one fresh vehicle status on demand."""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    data = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([ExeedRefreshButton(data["coordinator"], entry, data["device_info"])])


class ExeedRefreshButton(CoordinatorEntity, ButtonEntity):
    """Trigger one status fetch.

    云端把「取车况」当作一次车控会话，会唤醒车辆；所以默认不再自动轮询，
    由用户按需点这个按钮（或调用 exeed.refresh 服务）取一次数。
    """

    _attr_has_entity_name = True
    _attr_name = "立即刷新车况"
    _attr_icon = "mdi:refresh"

    def __init__(self, coordinator, entry, device) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_refresh"
        self._attr_device_info = device

    async def async_press(self) -> None:
        await self.coordinator.async_request_refresh()
