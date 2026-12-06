"""DataUpdateCoordinator for 星途 EXEED."""
from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

import time

from .api import ExeedApi, ExeedAuthError, ExeedError
from .auth import KEEPALIVE_INTERVAL, keepalive, needs_warning, token_info
from .const import CONF_UPDATE_INTERVAL, DEFAULT_UPDATE_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


class ExeedCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Share a single status response between every entity."""

    def __init__(
        self, hass: HomeAssistant, entry: ConfigEntry, api: ExeedApi
    ) -> None:
        interval = entry.options.get(CONF_UPDATE_INTERVAL, DEFAULT_UPDATE_INTERVAL)
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=interval),
            config_entry=entry,
        )
        self.api = api
        self.vehicle: dict[str, Any] = {}
        self.failures = 0
        self._last_keepalive = 0.0
        self.token_info = token_info(api.eapp_token)
        if needs_warning(self.token_info):
            _LOGGER.warning(
                "eApp token 将在 %.1f 天后过期，请准备重新认证", self.token_info["days_left"]
            )

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            if not self.api.sdk_token_valid():
                await self.api.async_refresh_sdk_token()
            data = await self.api.async_fetch_status()
            self.failures = 0
            await self._async_maybe_keepalive()
            return data
        except ExeedAuthError as err:
            # One retry: the access token may simply have expired server-side.
            try:
                await self.api.async_refresh_sdk_token()
                data = await self.api.async_fetch_status()
                self.failures = 0
                return data
            except ExeedAuthError as err2:
                raise ConfigEntryAuthFailed(str(err2)) from err2
            except ExeedError as err2:
                raise UpdateFailed(str(err2)) from err2
        except ExeedError as err:
            self.failures += 1
            raise UpdateFailed(str(err)) from err

    async def _async_maybe_keepalive(self) -> None:
        """Touch the eApp session every few hours (best effort)."""
        now = time.time()
        if now - self._last_keepalive < KEEPALIVE_INTERVAL:
            return
        self._last_keepalive = now
        await keepalive(self.api)
