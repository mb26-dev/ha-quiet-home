"""Binary sensors for Quiet Home."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import QuietHomeConfigEntry
from .entity import QuietHomeEntity


async def async_setup_entry(hass: HomeAssistant, entry: QuietHomeConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    c = entry.runtime_data
    async_add_entities([OnScreen(c, entry, "on_screen"), Screensaver(c, entry, "screensaver"), HaLink(c, entry, "ha_link")])


class OnScreen(QuietHomeEntity, BinarySensorEntity):
    """Quiet Home is in front (not an HDMI input or another app)."""

    _attr_icon = "mdi:home-variant"

    @property
    def is_on(self) -> bool:
        return not self._get("qh", "paused", default=True)


class Screensaver(QuietHomeEntity, BinarySensorEntity):
    _attr_icon = "mdi:weather-night"

    @property
    def is_on(self) -> bool:
        return bool(self._get("qh", "saver", default=False))


class HaLink(QuietHomeEntity, BinarySensorEntity):
    """The TV's own connection to Home Assistant."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def is_on(self) -> bool:
        return bool(self._get("ha", "connected", default=False))
