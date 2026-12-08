"""Config flow for 星途 EXEED."""
from __future__ import annotations

import logging
from typing import Any

import aiohttp
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers import selector

from .api import ExeedApi, normalize_token, ExeedError
from .const import (
    ADDRESS_CITY,
    ADDRESS_DISTRICT,
    ADDRESS_FULL,
    CONF_ADDRESS_LEVEL,
    CONF_AMAP_KEY,
    CONF_EAPP_TOKEN,
    CONF_MOBILE,
    CONF_UPDATE_INTERVAL,
    CONF_VIN,
    DEFAULT_ADDRESS_LEVEL,
    DEFAULT_UPDATE_INTERVAL,
    DOMAIN,
    MIN_UPDATE_INTERVAL,
)

_LOGGER = logging.getLogger(__name__)


class ExeedConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        """Step 1: choose authentication method."""
        if user_input is not None:
            return await self.async_step_token()
        # 目前只有 eApp token 路径可验证，直接进入该步骤，不展示空表单
        return await self.async_step_token()

    async def async_step_token(self, user_input: dict[str, Any] | None = None):
        """eApp token based setup (the only path verified end-to-end today)."""
        errors: dict[str, str] = {}
        if user_input is not None:
            token = normalize_token(user_input[CONF_EAPP_TOKEN])
            session = async_get_clientsession(self.hass)
            api = ExeedApi(session, vin="", eapp_token=token)
            try:
                vehicles = await api.async_vehicles()
                if not vehicles:
                    errors["base"] = "no_vehicle"
                else:
                    vin = vehicles[0].get("vin") or vehicles[0].get("VIN")
                    api.vin = vin
                    if not api.sdk_token_valid():
                        await api.async_refresh_sdk_token()
                    await api.async_vehicle_details()
                    await self.async_set_unique_id(vin)
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(
                        title=f"星途 {vin[-6:]}",
                        data={CONF_EAPP_TOKEN: token, CONF_VIN: vin,
                              "sdk_token": api.sdk_token, "user_id": api.user_id},
                    )
            except ExeedError as err:
                _LOGGER.warning("eApp token check failed: %s", err)
                errors["base"] = "auth"
            except aiohttp.ClientError:
                errors["base"] = "cannot_connect"
        return self.async_show_form(
            step_id="token",
            data_schema=vol.Schema(
                {vol.Required(CONF_EAPP_TOKEN): selector.TextSelector(
                    selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD))}
            ),
            errors=errors,
            description_placeholders={
                "hint": "当前仅「eApp token」路径已完整验证；短信登录链路仍在验证中。"
            },
        )

    async def async_step_reauth(self, entry_data: dict[str, Any]):
        """Re-authenticate: ask for a fresh eApp token."""
        return await self.async_step_token()

    async def async_step_sms(self, user_input: dict[str, Any] | None = None):
        """Placeholder for the SMS flow (not enabled until verified)."""
        return self.async_abort(reason="sms_not_verified")

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return ExeedOptionsFlow(config_entry)


class ExeedOptionsFlow(config_entries.OptionsFlow):
    """Polling interval options."""

    def __init__(self, entry) -> None:
        self.entry = entry

    async def async_step_init(self, user_input: dict[str, Any] | None = None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_UPDATE_INTERVAL,
                        default=self.entry.options.get(
                            CONF_UPDATE_INTERVAL, DEFAULT_UPDATE_INTERVAL),
                    ): vol.All(vol.Coerce(int), vol.Range(min=MIN_UPDATE_INTERVAL, max=3600)),
                    vol.Optional(
                        CONF_AMAP_KEY,
                        default=self.entry.options.get(CONF_AMAP_KEY, ""),
                    ): str,
                    vol.Required(
                        CONF_ADDRESS_LEVEL,
                        default=self.entry.options.get(
                            CONF_ADDRESS_LEVEL, DEFAULT_ADDRESS_LEVEL),
                    ): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=[
                                {"value": ADDRESS_FULL,
                                 "label": "完整地址（含小区/道路，最长）"},
                                {"value": ADDRESS_DISTRICT,
                                 "label": "到区县（省+市+区）"},
                                {"value": ADDRESS_CITY,
                                 "label": "到城市（省+市，最短）"},
                            ],
                            mode=selector.SelectSelectorMode.LIST,
                        )
                    ),
                }
            ),
        )
