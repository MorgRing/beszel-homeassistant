"""Data coordinator for Beszel systems."""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)

from .api import BeszelApiClient, BeszelApiError
from .const import DOMAIN, SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)


class BeszelCoordinator(DataUpdateCoordinator[dict[str, dict[str, Any]]]):
    """Fetch systems and their latest statistics from Beszel."""

    def __init__(self, hass: HomeAssistant, client: BeszelApiClient) -> None:
        """Initialize the coordinator."""
        self.client = client
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=SCAN_INTERVAL,
        )

    async def _async_update_data(self) -> dict[str, dict[str, Any]]:
        """Fetch all visible systems and their latest one-minute statistics."""
        try:
            systems = await self.client.get_systems()
            data: dict[str, dict[str, Any]] = {}

            for system in systems:
                system_id = system.get("id")
                if not isinstance(system_id, str) or not system_id:
                    _LOGGER.warning("Skipping a Beszel system without an ID")
                    continue

                stats_record = await self.client.get_latest_system_stats(system_id)
                stats = stats_record.get("stats", {}) if stats_record else {}
                if not isinstance(stats, dict):
                    stats = {}

                data[system_id] = {
                    "system": system,
                    "stats": stats,
                }

            return data
        except BeszelApiError as err:
            raise UpdateFailed(f"Error communicating with Beszel: {err}") from err
