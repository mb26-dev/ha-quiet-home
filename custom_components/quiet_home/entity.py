"""Base entity for Quiet Home."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import QuietHomeCoordinator


class QuietHomeEntity(CoordinatorEntity[QuietHomeCoordinator]):
    """One device per TV."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: QuietHomeCoordinator, entry: ConfigEntry, key: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_translation_key = key
        tv = (coordinator.data or {}).get("tv", {})
        qh = (coordinator.data or {}).get("qh", {})
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=tv.get("name") or "Samsung TV",
            manufacturer="Samsung",
            model=tv.get("model"),
            sw_version=qh.get("version"),
            hw_version=tv.get("fw"),
            configuration_url=f"http://{entry.data['host']}:{entry.data['port']}",
        )

    def _get(self, *path: str, default=None):
        node = self.coordinator.data or {}
        for part in path:
            if not isinstance(node, dict):
                return default
            node = node.get(part)
        return default if node is None else node
