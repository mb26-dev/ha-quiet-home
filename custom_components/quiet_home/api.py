"""Small client for the Quiet Home LAN API on the TV (port 8140)."""

from __future__ import annotations

import asyncio
from typing import Any

import aiohttp


class QuietHomeError(Exception):
    """The TV could not be reached."""


class QuietHomeAuthError(QuietHomeError):
    """The TV refused the key."""


class QuietHomeClient:
    """Talks to Quiet Home on a Samsung TV."""

    def __init__(self, session: aiohttp.ClientSession, host: str, port: int, key: str) -> None:
        self._session = session
        self._base = f"http://{host}:{port}"
        self._headers = {"X-QH-Key": key}

    async def _request(self, method: str, path: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        try:
            async with asyncio.timeout(10):
                async with self._session.request(
                    method, self._base + path, json=payload, headers=self._headers
                ) as resp:
                    if resp.status == 401:
                        raise QuietHomeAuthError("wrong key")
                    if resp.status >= 400:
                        raise QuietHomeError(f"HTTP {resp.status}")
                    data = await resp.json(content_type=None)
        except QuietHomeError:
            raise
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise QuietHomeError(str(err) or err.__class__.__name__) from err
        if not isinstance(data, dict):
            raise QuietHomeError("unexpected answer")
        return data

    async def state(self) -> dict[str, Any]:
        """Everything the phone page shows."""
        data = await self._request("GET", "/api/qh/web/state")
        if not data.get("ok"):
            raise QuietHomeError(str(data.get("error") or "not ok"))
        return data

    async def act(self, action: str, **extra: Any) -> dict[str, Any]:
        """Run an action on the TV (home, saver, cams, source, volume, brightness, ...)."""
        return await self._request("POST", "/api/qh/web/act", {"a": action, **extra})

    async def notify(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Show a popup over whatever is on screen."""
        return await self._request("POST", "/api/qh/notify", payload)
