"""Config flow for Quiet Home."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, TextSelectorType

from .api import QuietHomeAuthError, QuietHomeClient, QuietHomeError
from .const import CONF_KEY, DEFAULT_PORT, DOMAIN


def _schema(defaults: Mapping[str, Any]) -> vol.Schema:
    return vol.Schema(
        {
            vol.Required(CONF_HOST, default=defaults.get(CONF_HOST, "")): str,
            vol.Required(CONF_PORT, default=defaults.get(CONF_PORT, DEFAULT_PORT)): vol.All(vol.Coerce(int), vol.Range(min=1, max=65535)),
            vol.Required(CONF_KEY, default=defaults.get(CONF_KEY, "")): TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD)),
        }
    )


class QuietHomeConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add a TV by address and LAN key."""

    VERSION = 1

    async def _check(self, data: Mapping[str, Any]) -> tuple[dict[str, str], dict[str, Any] | None]:
        client = QuietHomeClient(async_get_clientsession(self.hass), data[CONF_HOST], data[CONF_PORT], data[CONF_KEY])
        try:
            return {}, await client.state()
        except QuietHomeAuthError:
            return {"base": "invalid_auth"}, None
        except QuietHomeError:
            return {"base": "cannot_connect"}, None

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            user_input[CONF_HOST] = user_input[CONF_HOST].strip()
            await self.async_set_unique_id(f"{user_input[CONF_HOST]}:{user_input[CONF_PORT]}")
            self._abort_if_unique_id_configured()
            errors, state = await self._check(user_input)
            if not errors and state is not None:
                name = (state.get("tv") or {}).get("name") or "Samsung TV"
                return self.async_create_entry(title=name, data=user_input)
        return self.async_show_form(step_id="user", data_schema=_schema(user_input or {}), errors=errors)

    async def async_step_reauth(self, entry_data: Mapping[str, Any]) -> ConfigFlowResult:
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        entry = self._get_reauth_entry()
        if user_input is not None:
            data = {**entry.data, CONF_KEY: user_input[CONF_KEY]}
            errors, _state = await self._check(data)
            if not errors:
                return self.async_update_reload_and_abort(entry, data=data)
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_KEY): TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))}),
            errors=errors,
        )

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        entry = self._get_reconfigure_entry()
        if user_input is not None:
            user_input[CONF_HOST] = user_input[CONF_HOST].strip()
            errors, _state = await self._check(user_input)
            if not errors:
                unique_id = f"{user_input[CONF_HOST]}:{user_input[CONF_PORT]}"
                if unique_id != entry.unique_id:
                    await self.async_set_unique_id(unique_id)
                    self._abort_if_unique_id_configured()
                return self.async_update_reload_and_abort(entry, unique_id=unique_id, data=user_input)
        return self.async_show_form(step_id="reconfigure", data_schema=_schema(user_input or entry.data), errors=errors)
