"""Input select for Quiet Home."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import UpdateFailed

from . import QuietHomeConfigEntry
from .const import SOURCE_HOME
from .entity import QuietHomeEntity


async def async_setup_entry(hass: HomeAssistant, entry: QuietHomeConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    async_add_entities([InputSelect(entry.runtime_data, entry, "input"), SleepSelect(entry.runtime_data, entry, "sleep_timer")])


class InputSelect(QuietHomeEntity, SelectEntity):
    """Quiet Home or one of the HDMI inputs the TV knows."""

    _attr_icon = "mdi:video-input-hdmi"

    def _inputs(self) -> list[dict]:
        return [i for i in (self._get("inputs", default=[]) or []) if isinstance(i, dict) and i.get("n") and not i.get("hidden")]

    @property
    def options(self) -> list[str]:
        return [SOURCE_HOME] + [str(i.get("name") or f"HDMI {i['n']}") for i in self._inputs()]

    @property
    def current_option(self) -> str | None:
        src = self._get("source")
        if src == "home":
            return SOURCE_HOME
        for i in self._inputs():
            if f"hdmi{i['n']}" == src:
                return str(i.get("name") or f"HDMI {i['n']}")
        return None

    async def async_select_option(self, option: str) -> None:
        try:
            if option == SOURCE_HOME:
                await self.coordinator.async_act("home")
                return
            for i in self._inputs():
                if str(i.get("name") or f"HDMI {i['n']}") == option:
                    await self.coordinator.async_act("source", n=int(i["n"]))
                    return
        except UpdateFailed as err:
            raise HomeAssistantError(str(err)) from err
        raise HomeAssistantError(f"Unknown input {option}")


SLEEP_OPTIONS = ["off", "30", "60", "90", "120"]


class SleepSelect(QuietHomeEntity, SelectEntity):
    """Turns the TV off after the chosen time."""

    _attr_icon = "mdi:sleep"
    _attr_options = SLEEP_OPTIONS
    _attr_translation_key = "sleep_timer"

    @property
    def current_option(self) -> str | None:
        sl = self._get("sleep", default={}) or {}
        if not sl.get("on"):
            return "off"
        left = int(sl.get("left") or 0)
        # the nearest preset at or above the time that is left
        return next((o for o in SLEEP_OPTIONS[1:] if int(o) >= left), "120")

    async def async_select_option(self, option: str) -> None:
        try:
            await self.coordinator.async_act("sleep", m=0 if option == "off" else int(option))
        except UpdateFailed as err:
            raise HomeAssistantError(str(err)) from err
