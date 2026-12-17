"""Tests for setting up the Beszel integration in Home Assistant."""

from unittest.mock import patch

from homeassistant.const import CONF_PASSWORD, CONF_USERNAME

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.beszel.const import CONF_URL, DOMAIN


async def test_setup_entry_creates_cpu_memory_and_disk_sensors(
    hass, enable_custom_integrations
) -> None:
    """A config entry creates three sensors for each Beszel system."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_URL: "http://beszel.local",
            CONF_USERNAME: "test-user",
            CONF_PASSWORD: "test-password",
        },
    )
    entry.add_to_hass(hass)

    with (
        patch(
            "custom_components.beszel.BeszelApiClient.get_systems",
            return_value=[{"id": "system-1", "name": "Test server"}],
        ),
        patch(
            "custom_components.beszel.BeszelApiClient.get_latest_system_stats",
            return_value={
                "stats": {
                    "cpu": 12.5,
                    "mp": 48.0,
                    "dp": 63.0,
                }
            },
        ),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    sensor_states = hass.states.async_all("sensor")
    assert len(sensor_states) == 3
    assert {state.state for state in sensor_states} == {"12.5", "48.0", "63.0"}
