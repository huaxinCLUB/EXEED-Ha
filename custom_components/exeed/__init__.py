"""星途 EXEED read-only integration for Home Assistant."""
from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import DeviceInfo

from .api import ExeedApi
from .const import CONF_EAPP_TOKEN, CONF_VIN, DOMAIN
from .coordinator import ExeedCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.DEVICE_TRACKER]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up one vehicle."""
    session = async_get_clientsession(hass)
    vin = entry.data[CONF_VIN]
    api = ExeedApi(
        session,
        vin=vin,
        eapp_token=entry.data[CONF_EAPP_TOKEN],
        sdk_token=entry.data.get("sdk_token"),
        user_id=entry.data.get("user_id"),
    )
    coordinator = ExeedCoordinator(hass, entry, api)
    await coordinator.async_config_entry_first_refresh()

    device_info = DeviceInfo(
        identifiers={(DOMAIN, vin)},
        name=f"星途 {vin[-6:]}",
        manufacturer="EXEED",
        model="星纪元 ES",
    )
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        "coordinator": coordinator,
        "api": api,
        "device_info": device_info,
    }
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    _LOGGER.info(
        "星途 %s 已加载：车况字段 %d 个，实体平台 %s",
        vin[-6:],
        len(coordinator.data or {}),
        ", ".join(p.value for p in PLATFORMS),
    )
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)
