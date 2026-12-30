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
    c = entry.runtime_data
    async_add_entities([
        InputSelect(c, entry, "input"), SleepSelect(c, entry, "sleep_timer"),
        BackgroundSelect(c, entry, "background"), SaverDelaySelect(c, entry, "screensaver_delay"),
    ])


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


BACKGROUND_OPTIONS = ["auto", "photo", "shuffle", "black"]


class BackgroundSelect(QuietHomeEntity, SelectEntity):
    """Dashboard background: time of day, one own photo, own photos in rotation, or black."""

    _attr_icon = "mdi:image-area"
    _attr_options = BACKGROUND_OPTIONS
    _attr_translation_key = "background"

    @property
    def current_option(self) -> str | None:
        mode = self._get("wall", "mode")
        return mode if mode in BACKGROUND_OPTIONS else None

    @property
    def extra_state_attributes(self) -> dict:
        return {"photo": self._get("wall", "photo"), "photos": len(self._get("photos", default=[]) or [])}

    async def async_select_option(self, option: str) -> None:
        if option in ("photo", "shuffle") and not self._get("photos", default=[]):
            raise HomeAssistantError("Upload photos on the phone page first")
        try:
            await self.coordinator.async_act("wall", v=option, f=self._get("wall", "photo", default=""))
        except UpdateFailed as err:
            raise HomeAssistantError(str(err)) from err


SAVER_OPTIONS = ["off", "2", "5", "10", "15", "30"]


class SaverDelaySelect(QuietHomeEntity, SelectEntity):
    """Minutes without a key press before the screensaver starts."""

    _attr_icon = "mdi:timer-cog-outline"
    _attr_options = SAVER_OPTIONS
    _attr_translation_key = "screensaver_delay"

    @property
    def current_option(self) -> str | None:
        m = self._get("saver", "after")
        if m is None:
            return None
        return "off" if int(m) == 0 else (str(int(m)) if str(int(m)) in SAVER_OPTIONS else None)

    async def async_select_option(self, option: str) -> None:
        try:
            await self.coordinator.async_act("saverset", m=0 if option == "off" else int(option))
        except UpdateFailed as err:
            raise HomeAssistantError(str(err)) from err
