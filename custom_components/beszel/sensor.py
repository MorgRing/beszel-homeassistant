"""Sensors provided by the Beszel integration."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import BeszelCoordinator

SENSOR_DESCRIPTIONS = (
    SensorEntityDescription(
        key="cpu",
        name="CPU",
        icon="mdi:cpu-64-bit",
        native_unit_of_measurement=PERCENTAGE,
    ),
    SensorEntityDescription(
        key="mp",
        name="Memory",
        icon="mdi:memory",
        native_unit_of_measurement=PERCENTAGE,
    ),
    SensorEntityDescription(
        key="dp",
        name="Disk",
        icon="mdi:harddisk",
        native_unit_of_measurement=PERCENTAGE,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry[BeszelCoordinator],
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Beszel sensors and add entities for systems discovered later."""
    coordinator = entry.runtime_data
    known_system_ids: set[str] = set()

    def add_new_systems() -> None:
        """Add sensors for systems not seen during earlier updates."""
        new_systems = [
            (system_id, system_data)
            for system_id, system_data in coordinator.data.items()
            if system_id not in known_system_ids
        ]
        if not new_systems:
            return

        entities = [
            BeszelSensor(coordinator, system_id, description, system_data)
            for system_id, system_data in new_systems
            for description in SENSOR_DESCRIPTIONS
        ]
        known_system_ids.update(system_id for system_id, _ in new_systems)
        async_add_entities(entities)

    add_new_systems()
    entry.async_on_unload(coordinator.async_add_listener(add_new_systems))


class BeszelSensor(CoordinatorEntity[BeszelCoordinator], SensorEntity):
    """Representation of a single Beszel system metric."""

    entity_description: SensorEntityDescription

    def __init__(
        self,
        coordinator: BeszelCoordinator,
        system_id: str,
        description: SensorEntityDescription,
        system_data: dict[str, Any],
    ) -> None:
        """Initialize the Beszel sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._system_id = system_id
        self._attr_unique_id = f"{system_id}_{description.key}"
        system = system_data.get("system", {})
        system_name = system.get("name") or system.get("host") or system_id
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, system_id)},
            name=system_name,
            manufacturer="Beszel",
            model="Monitored system",
        )

    @property
    def native_value(self) -> float | int | None:
        """Return the latest metric value."""
        system_data = self.coordinator.data.get(self._system_id, {})
        stats = system_data.get("stats", {})
        value = stats.get(self.entity_description.key)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return None
        return value
