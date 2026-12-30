"""Buttons for Quiet Home."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import UpdateFailed

from . import QuietHomeConfigEntry
from .entity import QuietHomeEntity

BUTTONS = (
    ("show_home", "home", "mdi:home", None),
    ("screensaver", "saver", "mdi:weather-night", None),
    ("cameras", "cams", "mdi:cctv", None),
    ("quick_controls", "panel", "mdi:lightbulb-group", None),
    ("test_doorbell", "doorbell_test", "mdi:doorbell-video", EntityCategory.DIAGNOSTIC),
    ("test_question", "question_test", "mdi:chat-question", EntityCategory.DIAGNOSTIC),
    ("test_popup", "notify", "mdi:message-badge", EntityCategory.DIAGNOSTIC),
    ("reload_dashboard", "reload", "mdi:refresh", EntityCategory.DIAGNOSTIC),
    ("restart", "restart", "mdi:restart", EntityCategory.DIAGNOSTIC),
)


async def async_setup_entry(hass: HomeAssistant, entry: QuietHomeConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    c = entry.runtime_data
    async_add_entities(QuietHomeButton(c, entry, key, action, icon, cat) for key, action, icon, cat in BUTTONS)


class QuietHomeButton(QuietHomeEntity, ButtonEntity):
    def __init__(self, coordinator, entry, key: str, action: str, icon: str, category) -> None:
        super().__init__(coordinator, entry, key)
        self._action = action
        self._attr_icon = icon
        self._attr_entity_category = category

    async def async_press(self) -> None:
        try:
            await self.coordinator.async_act(self._action)
        except UpdateFailed as err:
            raise HomeAssistantError(str(err)) from err
