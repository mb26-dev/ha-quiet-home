"""Quiet Home - a Samsung TV running Quiet Home as a device in Home Assistant."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT, Platform
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.typing import ConfigType

from .api import QuietHomeClient, QuietHomeError
from .const import (
    ATTR_COLOR,
    ATTR_DURATION,
    ATTR_MESSAGE,
    ATTR_TITLE,
    CONF_KEY,
    DOMAIN,
    SERVICE_NOTIFY,
)
from .coordinator import QuietHomeCoordinator

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.BUTTON, Platform.SELECT, Platform.NUMBER, Platform.SWITCH]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

NOTIFY_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_MESSAGE): cv.string,
        vol.Optional(ATTR_TITLE): cv.string,
        vol.Optional(ATTR_COLOR): cv.string,
        vol.Optional(ATTR_DURATION): vol.All(vol.Coerce(int), vol.Range(min=3, max=300)),
        vol.Optional("config_entry_id"): cv.string,
    }
)

ASK_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_MESSAGE): cv.string,
        vol.Optional(ATTR_TITLE): cv.string,
        vol.Optional("id"): cv.string,
        vol.Optional("actions"): vol.All(cv.ensure_list, [vol.Any(cv.string, {vol.Required("id"): cv.string, vol.Optional("title"): cv.string})], vol.Length(min=1, max=3)),
        vol.Optional(ATTR_COLOR): cv.string,
        vol.Optional("timeout"): vol.All(vol.Coerce(int), vol.Range(min=10, max=600)),
        vol.Optional("config_entry_id"): cv.string,
    }
)

CAMERA_SCHEMA = vol.Schema(
    {
        vol.Optional("camera"): cv.string,
        vol.Optional(ATTR_TITLE): cv.string,
        vol.Optional(ATTR_MESSAGE): cv.string,
        vol.Optional(ATTR_DURATION): vol.All(vol.Coerce(int), vol.Range(min=5, max=180)),
        vol.Optional("config_entry_id"): cv.string,
    }
)

type QuietHomeConfigEntry = ConfigEntry[QuietHomeCoordinator]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the notify service once."""

    async def _send(call: ServiceCall, payload: dict[str, Any]) -> None:
        entries = hass.config_entries.async_loaded_entries(DOMAIN)
        wanted = call.data.get("config_entry_id")
        if wanted:
            entries = [e for e in entries if e.entry_id == wanted]
        if not entries:
            raise HomeAssistantError("No Quiet Home TV is set up")
        errors = []
        for entry in entries:
            try:
                await entry.runtime_data.client.notify(payload)
            except QuietHomeError as err:
                errors.append(f"{entry.title}: {err}")
        if errors and len(errors) == len(entries):
            raise HomeAssistantError("TV not reachable: " + "; ".join(errors))

    async def _notify(call: ServiceCall) -> None:
        payload: dict[str, Any] = {"message": call.data[ATTR_MESSAGE]}
        for key in (ATTR_TITLE, ATTR_COLOR, ATTR_DURATION):
            if key in call.data:
                payload[key] = call.data[key]
        await _send(call, payload)

    async def _ask(call: ServiceCall) -> None:
        actions = [a if isinstance(a, dict) else {"id": a, "title": a} for a in call.data.get("actions") or ["Yes", "No"]]
        payload: dict[str, Any] = {"type": "question", "message": call.data[ATTR_MESSAGE], "id": call.data.get("id", "question"),
                                   "actions": [{"id": a["id"], "title": a.get("title", a["id"])} for a in actions]}
        for key in (ATTR_TITLE, ATTR_COLOR, "timeout"):
            if key in call.data:
                payload[key] = call.data[key]
        await _send(call, payload)

    async def _camera(call: ServiceCall) -> None:
        payload: dict[str, Any] = {"type": "doorbell"}
        for key in ("camera", ATTR_TITLE, ATTR_MESSAGE, ATTR_DURATION):
            if key in call.data:
                payload[key] = call.data[key]
        await _send(call, payload)

    hass.services.async_register(DOMAIN, SERVICE_NOTIFY, _notify, schema=NOTIFY_SCHEMA)
    hass.services.async_register(DOMAIN, "ask", _ask, schema=ASK_SCHEMA)
    hass.services.async_register(DOMAIN, "show_camera", _camera, schema=CAMERA_SCHEMA)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: QuietHomeConfigEntry) -> bool:
    """Set up one TV."""
    client = QuietHomeClient(async_get_clientsession(hass), entry.data[CONF_HOST], entry.data[CONF_PORT], entry.data[CONF_KEY])
    coordinator = QuietHomeCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: QuietHomeConfigEntry) -> bool:
    """Unload one TV."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
