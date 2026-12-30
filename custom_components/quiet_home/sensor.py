"""Sensors for Quiet Home."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorEntityDescription, SensorStateClass
from homeassistant.const import PERCENTAGE, SIGNAL_STRENGTH_DECIBELS_MILLIWATT, EntityCategory, UnitOfInformation, UnitOfTemperature, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from . import QuietHomeConfigEntry
from .const import SOURCE_HOME
from .entity import QuietHomeEntity


def _pct(used: float, total: float) -> float | None:
    return round(used / total * 100, 1) if total else None


def _source(d: dict[str, Any]) -> str | None:
    src = d.get("source")
    if src == "home":
        return SOURCE_HOME
    for i in d.get("inputs") or []:
        if f"hdmi{i.get('n')}" == src:
            return i.get("name")
    return src


def _boot(d: dict[str, Any]) -> datetime | None:
    up = (d.get("tv") or {}).get("uptime")
    if not up:
        return None
    return (dt_util.utcnow() - timedelta(seconds=int(up))).replace(second=0, microsecond=0)


@dataclass(frozen=True, kw_only=True)
class QhSensorDescription(SensorEntityDescription):
    value: Callable[[dict[str, Any]], Any]
    attrs: Callable[[dict[str, Any]], dict[str, Any]] | None = None


SENSORS: tuple[QhSensorDescription, ...] = (
    QhSensorDescription(key="source", icon="mdi:television-play", value=_source),
    QhSensorDescription(
        key="load", icon="mdi:speedometer", state_class=SensorStateClass.MEASUREMENT, entity_category=EntityCategory.DIAGNOSTIC,
        suggested_display_precision=1, value=lambda d: ((d.get("tv") or {}).get("load") or [None])[0],
    ),
    QhSensorDescription(
        key="memory", icon="mdi:memory", native_unit_of_measurement=PERCENTAGE, state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value=lambda d: _pct(d["tv"]["mem"]["total"] - d["tv"]["mem"]["avail"], d["tv"]["mem"]["total"]),
    ),
    QhSensorDescription(
        key="swap", icon="mdi:swap-horizontal", native_unit_of_measurement=PERCENTAGE, state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value=lambda d: _pct(d["tv"]["swap"]["total"] - d["tv"]["swap"]["free"], d["tv"]["swap"]["total"]),
    ),
    QhSensorDescription(
        key="storage_free", icon="mdi:harddisk", native_unit_of_measurement=UnitOfInformation.GIGABYTES,
        device_class=SensorDeviceClass.DATA_SIZE, state_class=SensorStateClass.MEASUREMENT, entity_category=EntityCategory.DIAGNOSTIC,
        suggested_display_precision=1, value=lambda d: round(d["tv"]["disk"]["size"] - d["tv"]["disk"]["used"], 1),
    ),
    QhSensorDescription(
        key="wifi_signal", native_unit_of_measurement=SIGNAL_STRENGTH_DECIBELS_MILLIWATT, device_class=SensorDeviceClass.SIGNAL_STRENGTH,
        state_class=SensorStateClass.MEASUREMENT, entity_category=EntityCategory.DIAGNOSTIC,
        value=lambda d: (d.get("tv") or {}).get("wifi", {}).get("dbm"),
    ),
    QhSensorDescription(
        key="app_memory", icon="mdi:application-cog", native_unit_of_measurement=UnitOfInformation.MEGABYTES,
        device_class=SensorDeviceClass.DATA_SIZE, state_class=SensorStateClass.MEASUREMENT, entity_category=EntityCategory.DIAGNOSTIC,
        suggested_display_precision=0, value=lambda d: (d.get("qh") or {}).get("rss"),
    ),
    QhSensorDescription(
        key="soc_temperature", native_unit_of_measurement=UnitOfTemperature.CELSIUS, device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT, entity_category=EntityCategory.DIAGNOSTIC, suggested_display_precision=0,
        value=lambda d: (d.get("tv") or {}).get("temp") or None,
    ),
    QhSensorDescription(
        key="apps_in_memory", icon="mdi:application-outline", state_class=SensorStateClass.MEASUREMENT, entity_category=EntityCategory.DIAGNOSTIC,
        value=lambda d: len((d.get("tv") or {}).get("running") or []),
        attrs=lambda d: {"apps": [a.get("name") for a in (d.get("tv") or {}).get("running") or []]},
    ),
    QhSensorDescription(
        key="sleep_left", icon="mdi:timer-sand", native_unit_of_measurement=UnitOfTime.MINUTES,
        value=lambda d: (d.get("sleep") or {}).get("left") if (d.get("sleep") or {}).get("on") else 0,
    ),
    QhSensorDescription(
        key="last_boot", device_class=SensorDeviceClass.TIMESTAMP, entity_category=EntityCategory.DIAGNOSTIC, value=_boot,
    ),
)


async def async_setup_entry(hass: HomeAssistant, entry: QuietHomeConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator = entry.runtime_data
    async_add_entities(QuietHomeSensor(coordinator, entry, d) for d in SENSORS)


class QuietHomeSensor(QuietHomeEntity, SensorEntity):
    entity_description: QhSensorDescription

    def __init__(self, coordinator, entry, description: QhSensorDescription) -> None:
        super().__init__(coordinator, entry, description.key)
        self.entity_description = description

    @property
    def native_value(self):
        try:
            return self.entity_description.value(self.coordinator.data or {})
        except (KeyError, TypeError, IndexError, ZeroDivisionError):
            return None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if self.entity_description.attrs is None:
            return None
        try:
            return self.entity_description.attrs(self.coordinator.data or {})
        except (KeyError, TypeError):
            return None
