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
    async_add_entities([
        OnScreen(c, entry, "on_screen"), Screensaver(c, entry, "screensaver"), HaLink(c, entry, "ha_link"),
        HaEvents(c, entry, "ha_events"), FirmwareUpdate(c, entry, "firmware_update"),
    ])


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


class HaEvents(QuietHomeEntity, BinarySensorEntity):
    """The TV listens to Home Assistant events live (notifications, questions, doorbell)."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def is_on(self) -> bool:
        return bool(self._get("ha", "events", default=False))


class FirmwareUpdate(QuietHomeEntity, BinarySensorEntity):
    """On when the TV has downloaded a firmware update on its own.

    Installing it would replace the rooted firmware and remove Quiet Home, so this is a warning.
    """

    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_icon = "mdi:package-down"

    @property
    def available(self) -> bool:
        return super().available and self._get("tv", "update_waiting") is not None

    @property
    def is_on(self) -> bool:
        return self._get("tv", "update_waiting") is True
