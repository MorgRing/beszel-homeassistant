"""The Beszel Home Assistant integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import BeszelApiClient
from .const import CONF_URL, DOMAIN, PLATFORMS
from .coordinator import BeszelCoordinator

type BeszelConfigEntry = ConfigEntry[BeszelCoordinator]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Set up the Beszel integration from YAML (not supported)."""
    return True


async def async_setup_entry(hass: HomeAssistant, entry: BeszelConfigEntry) -> bool:
    """Set up Beszel from a config entry."""
    client = BeszelApiClient(
        entry.data[CONF_URL],
        entry.data[CONF_USERNAME],
        entry.data[CONF_PASSWORD],
        async_get_clientsession(hass),
    )
    coordinator = BeszelCoordinator(hass, client)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: BeszelConfigEntry) -> bool:
    """Unload a Beszel config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
