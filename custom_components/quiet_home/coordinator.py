"""Coordinator for Quiet Home."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import QuietHomeAuthError, QuietHomeClient, QuietHomeError
from .const import DOMAIN, SCAN_SECONDS

_LOGGER = logging.getLogger(__name__)


class QuietHomeCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Polls the TV. While the TV is off or asleep the entities are unavailable."""

    config_entry: ConfigEntry

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, client: QuietHomeClient) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=SCAN_SECONDS),
        )
        self.client = client

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            return await self.client.state()
        except QuietHomeAuthError as err:
            raise ConfigEntryAuthFailed("The TV refused the key") from err
        except QuietHomeError as err:
            raise UpdateFailed(f"TV not reachable: {err}") from err

    async def async_act(self, action: str, **extra: Any) -> None:
        """Run an action and refresh soon after."""
        try:
            await self.client.act(action, **extra)
        except QuietHomeError as err:
            raise UpdateFailed(f"TV not reachable: {err}") from err
        await self.async_request_refresh()
