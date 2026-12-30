"""Volume and brightness for Quiet Home."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import UpdateFailed

from . import QuietHomeConfigEntry
from .entity import QuietHomeEntity


async def async_setup_entry(hass: HomeAssistant, entry: QuietHomeConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    c = entry.runtime_data
    async_add_entities([Volume(c, entry, "volume"), Brightness(c, entry, "brightness")])


class Volume(QuietHomeEntity, NumberEntity):
    _attr_icon = "mdi:volume-high"
    _attr_native_min_value = 0
    _attr_native_max_value = 100
    _attr_native_step = 1
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_mode = NumberMode.SLIDER

    @property
    def native_value(self):
        return self._get("audio", "volume")

    async def async_set_native_value(self, value: float) -> None:
        try:
            await self.coordinator.async_act("volume", v=int(value))
        except UpdateFailed as err:
            raise HomeAssistantError(str(err)) from err


class Brightness(QuietHomeEntity, NumberEntity):
    _attr_icon = "mdi:brightness-6"
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER

    @property
    def native_min_value(self) -> float:
        return float(self._get("picture", "min", default=0))

    @property
    def native_max_value(self) -> float:
        return float(self._get("picture", "max", default=50))

    @property
    def native_value(self):
        return self._get("picture", "brightness")

    async def async_set_native_value(self, value: float) -> None:
        try:
            await self.coordinator.async_act("brightness", v=int(value))
        except UpdateFailed as err:
            raise HomeAssistantError(str(err)) from err
