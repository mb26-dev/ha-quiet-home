"""Switches for Quiet Home."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import UpdateFailed

from . import QuietHomeConfigEntry
from .entity import QuietHomeEntity


async def async_setup_entry(hass: HomeAssistant, entry: QuietHomeConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    async_add_entities([EveningDimming(entry.runtime_data, entry, "evening_dimming")])


class EveningDimming(QuietHomeEntity, SwitchEntity):
    """Darker dashboard and screensaver from 19:00 to 06:00."""

    _attr_icon = "mdi:weather-night"

    @property
    def is_on(self) -> bool | None:
        dim = self._get("wall", "dim")
        return None if dim is None else bool(dim)

    async def _set(self, on: bool) -> None:
        try:
            await self.coordinator.async_act("wall", v="dim_on" if on else "dim_off")
        except UpdateFailed as err:
            raise HomeAssistantError(str(err)) from err

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._set(False)
