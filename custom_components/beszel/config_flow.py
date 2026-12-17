"""Config flow for the Beszel integration."""

from __future__ import annotations

from typing import Any
from urllib.parse import urlparse

import probatio

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import BeszelApiClient, BeszelApiError, BeszelAuthError
from .const import DOMAIN

CONF_URL = "url"


class BeszelConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Beszel."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial setup step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            base_url = user_input[CONF_URL].strip().rstrip("/")
            parsed_url = urlparse(base_url)

            if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
                errors["base"] = "invalid_url"
            else:
                client = BeszelApiClient(
                    base_url,
                    user_input[CONF_USERNAME].strip(),
                    user_input[CONF_PASSWORD],
                    async_get_clientsession(self.hass),
                )

                try:
                    await client.authenticate()
                    await client.get_systems()
                except BeszelAuthError:
                    errors["base"] = "invalid_auth"
                except BeszelApiError:
                    errors["base"] = "cannot_connect"
                else:
                    unique_id = f"{base_url}|{user_input[CONF_USERNAME].strip()}"
                    await self.async_set_unique_id(unique_id)
                    self._abort_if_unique_id_configured()

                    return self.async_create_entry(
                        title=f"Beszel ({parsed_url.netloc})",
                        data={
                            CONF_URL: base_url,
                            CONF_USERNAME: user_input[CONF_USERNAME].strip(),
                            CONF_PASSWORD: user_input[CONF_PASSWORD],
                        },
                    )

        return self.async_show_form(
            step_id="user",
            data_schema=probatio.Schema(
                {
                    probatio.Required(CONF_URL): str,
                    probatio.Required(CONF_USERNAME): str,
                    probatio.Required(CONF_PASSWORD): str,
                }
            ),
            errors=errors,
        )
