"""The Beszel Home Assistant integration."""

from homeassistant.core import HomeAssistant

from .const import DOMAIN


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Set up the Beszel integration from YAML.

    The integration will use the config flow. YAML setup is intentionally
    not implemented in the initial scaffold.
    """
    return True
