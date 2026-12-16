"""The Beszel Home Assistant integration."""

from homeassistant.core import HomeAssistant


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Set up the Beszel integration.

    Runtime setup will be implemented alongside the verified Beszel API client.
    """
    return True
