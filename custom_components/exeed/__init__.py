"""星途 EXEED read-only integration for Home Assistant."""
from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo

from .api import ExeedApi
from .const import CONF_EAPP_TOKEN, CONF_VIN, DOMAIN
from .coordinator import ExeedCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.DEVICE_TRACKER, Platform.BUTTON]

SERVICE_REFRESH = "refresh"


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
    _async_enable_integration_defaults(hass, entry)
    _LOGGER.info(
        "星途 %s 已加载：车况字段 %d 个，实体平台 %s",
        vin[-6:],
        len(coordinator.data or {}),
        ", ".join(p.value for p in PLATFORMS),
    )
    _async_register_services(hass)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


def _async_register_services(hass: HomeAssistant) -> None:
    """exeed.refresh：立刻刷新所有已配置的车辆（手动模式下唯一的取数入口）。"""
    if hass.services.has_service(DOMAIN, SERVICE_REFRESH):
        return

    async def _async_refresh(call) -> None:
        for item in hass.data.get(DOMAIN, {}).values():
            coordinator = item.get("coordinator")
            if coordinator is not None:
                await coordinator.async_request_refresh()

    hass.services.async_register(DOMAIN, SERVICE_REFRESH, _async_refresh)


def _async_enable_integration_defaults(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """把旧版本遗留的「集成默认禁用」实体重新启用（v0.2.6 起全部默认启用）。

    实体注册表会记住 disabled_by=INTEGRATION，改默认值对老安装不生效，
    所以这里做一次幂等的迁移：只动 disabled_by==INTEGRATION 的，用户手动禁用
    （disabled_by==USER）的不碰。
    """
    registry = er.async_get(hass)
    changed = 0
    for reg in list(registry.entities.values()):
        if reg.config_entry_id != entry.entry_id:
            continue
        if reg.platform != DOMAIN:
            continue
        if reg.disabled_by is er.RegistryEntryDisabler.INTEGRATION:
            registry.async_update_entity(reg.entity_id, disabled_by=None)
            changed += 1
    if changed:
        _LOGGER.info("星途 %s：启用旧版本默认禁用的实体 %d 个", entry.data[CONF_VIN][-6:], changed)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)
