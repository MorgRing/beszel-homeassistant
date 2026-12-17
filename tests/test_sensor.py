"""Tests for Beszel sensor definitions."""

from homeassistant.const import PERCENTAGE

from custom_components.beszel.sensor import SENSOR_DESCRIPTIONS


def test_sensor_descriptions_cover_cpu_memory_and_disk() -> None:
    assert [description.key for description in SENSOR_DESCRIPTIONS] == [
        "cpu",
        "mp",
        "dp",
    ]
    assert all(
        description.native_unit_of_measurement == PERCENTAGE
        for description in SENSOR_DESCRIPTIONS
    )
