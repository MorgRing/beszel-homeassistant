"""Constants for the Beszel integration."""

from datetime import timedelta

from homeassistant.const import Platform

DOMAIN = "beszel"
CONF_URL = "url"
PLATFORMS = [Platform.SENSOR]
SCAN_INTERVAL = timedelta(seconds=30)
