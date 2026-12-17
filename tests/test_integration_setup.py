"""Tests for setting up the Beszel integration in Home Assistant."""

from unittest.mock import patch

from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.helpers import entity_registry as er

from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.beszel.const import CONF_URL, DOMAIN


def make_entry() -> MockConfigEntry:
    """Create a Beszel config entry for tests."""
    return MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_URL: "http://beszel.local",
            CONF_USERNAME: "test-user",
            CONF_PASSWORD: "test-password",
        },
    )


def get_sensor_state(hass, system_id: str, metric: str):
    """Return a sensor state by its stable integration unique ID."""
    registry = er.async_get(hass)
    entity_id = registry.async_get_entity_id(
        "sensor", DOMAIN, f"{system_id}_{metric}"
    )
    return hass.states.get(entity_id) if entity_id else None


async def test_setup_entry_creates_sensors_for_multiple_systems(
    hass, enable_custom_integrations
) -> None:
    """A config entry creates three sensors for every discovered system."""
    entry = make_entry()
    entry.add_to_hass(hass)

    with (
        patch(
            "custom_components.beszel.BeszelApiClient.get_systems",
            return_value=[
                {"id": "system-1", "name": "First server"},
                {"id": "system-2", "name": "Second server"},
            ],
        ),
        patch(
            "custom_components.beszel.BeszelApiClient.get_latest_system_stats",
            side_effect=[
                {"stats": {"cpu": 12.5, "mp": 48.0, "dp": 63.0}},
                {"stats": {"cpu": 20.0, "mp": 55.0, "dp": 70.0}},
            ],
        ),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    assert len(hass.states.async_all("sensor")) == 6
    assert get_sensor_state(hass, "system-1", "cpu").state == "12.5"
    assert get_sensor_state(hass, "system-2", "dp").state == "70.0"


async def test_sensor_values_update_after_coordinator_refresh(
    hass, enable_custom_integrations
) -> None:
    """Existing sensor states follow updated statistics."""
    entry = make_entry()
    entry.add_to_hass(hass)

    with (
        patch(
            "custom_components.beszel.BeszelApiClient.get_systems",
            return_value=[{"id": "system-1", "name": "Test server"}],
        ),
        patch(
            "custom_components.beszel.BeszelApiClient.get_latest_system_stats",
            side_effect=[
                {"stats": {"cpu": 12.5, "mp": 48.0, "dp": 63.0}},
                {"stats": {"cpu": 30.0, "mp": 60.0, "dp": 75.0}},
            ],
        ),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()

    assert get_sensor_state(hass, "system-1", "cpu").state == "30.0"
    assert get_sensor_state(hass, "system-1", "mp").state == "60.0"
    assert get_sensor_state(hass, "system-1", "dp").state == "75.0"


async def test_missing_or_invalid_stats_make_sensors_unavailable(
    hass, enable_custom_integrations
) -> None:
    """Missing and non-numeric metrics are exposed as unavailable."""
    entry = make_entry()
    entry.add_to_hass(hass)

    with (
        patch(
            "custom_components.beszel.BeszelApiClient.get_systems",
            return_value=[{"id": "system-1", "name": "Test server"}],
        ),
        patch(
            "custom_components.beszel.BeszelApiClient.get_latest_system_stats",
            return_value={"stats": {"cpu": "not-a-number", "mp": None, "dp": True}},
        ),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    assert get_sensor_state(hass, "system-1", "cpu").state == "unavailable"
    assert get_sensor_state(hass, "system-1", "mp").state == "unavailable"
    assert get_sensor_state(hass, "system-1", "dp").state == "unavailable"


async def test_new_system_adds_sensors_after_refresh(
    hass, enable_custom_integrations
) -> None:
    """Systems discovered during later updates get their own sensors."""
    entry = make_entry()
    entry.add_to_hass(hass)
    systems = [{"id": "system-1", "name": "First server"}]

    with (
        patch(
            "custom_components.beszel.BeszelApiClient.get_systems",
            side_effect=lambda: systems,
        ),
        patch(
            "custom_components.beszel.BeszelApiClient.get_latest_system_stats",
            return_value={"stats": {"cpu": 10.0, "mp": 40.0, "dp": 60.0}},
        ),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        assert len(hass.states.async_all("sensor")) == 3

        systems.append({"id": "system-2", "name": "Second server"})
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()

    assert len(hass.states.async_all("sensor")) == 6
    assert get_sensor_state(hass, "system-2", "cpu") is not None
    assert get_sensor_state(hass, "system-2", "mp") is not None
    assert get_sensor_state(hass, "system-2", "dp") is not None
