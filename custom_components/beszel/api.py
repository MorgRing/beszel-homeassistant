"""Asynchronous client for the Beszel Hub API."""

from __future__ import annotations

from typing import Any

import aiohttp


class BeszelApiError(Exception):
    """Raised when the Beszel API cannot complete a request."""


class BeszelAuthError(BeszelApiError):
    """Raised when Beszel rejects the supplied credentials or token."""


class BeszelApiClient:
    """Small client for the PocketBase API exposed by Beszel Hub."""

    def __init__(
        self,
        base_url: str,
        username: str,
        password: str,
        session: aiohttp.ClientSession,
    ) -> None:
        """Initialize the API client."""
        self._base_url = base_url.rstrip("/")
        self._username = username
        self._password = password
        self._session = session
        self._token: str | None = None

    async def authenticate(self) -> None:
        """Log in to Beszel and store the returned access token."""
        data = await self._request_json(
            "POST",
            "/api/collections/users/auth-with-password",
            json_data={
                "identity": self._username,
                "password": self._password,
            },
            authenticated=False,
        )
        token = data.get("token")
        if not isinstance(token, str) or not token:
            raise BeszelAuthError("Beszel did not return an authentication token.")
        self._token = token

    async def get_systems(self) -> list[dict[str, Any]]:
        """Return the systems visible to the configured Beszel user."""
        data = await self._request_json(
            "GET",
            "/api/collections/systems/records",
        )
        items = data.get("items")
        if not isinstance(items, list):
            raise BeszelApiError("Beszel returned an invalid systems response.")
        return items

    async def get_latest_system_stats(
        self,
        system_id: str,
        stats_type: str = "1m",
    ) -> dict[str, Any] | None:
        """Return the newest statistics record for one system."""
        if not system_id:
            raise ValueError("system_id must not be empty")

        data = await self._request_json(
            "GET",
            "/api/collections/system_stats/records",
            params={
                "filter": f'system = "{system_id}" && type = "{stats_type}"',
                "sort": "-created",
                "page": 1,
                "perPage": 1,
            },
        )
        items = data.get("items")
        if not isinstance(items, list):
            raise BeszelApiError("Beszel returned an invalid system statistics response.")
        return items[0] if items else None

    async def _request_json(
        self,
        method: str,
        endpoint: str,
        *,
        json_data: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
        authenticated: bool = True,
        retry_auth: bool = True,
    ) -> dict[str, Any]:
        """Send a request and decode its JSON response."""
        url = f"{self._base_url}/{endpoint.lstrip('/')}"
        headers = {"Accept": "application/json"}
        if authenticated and self._token:
            headers["Authorization"] = self._token

        try:
            async with self._session.request(
                method,
                url,
                json=json_data,
                params=params,
                headers=headers,
            ) as response:
                if response.status == 401:
                    if authenticated and retry_auth:
                        self._token = None
                        await self.authenticate()
                        return await self._request_json(
                            method,
                            endpoint,
                            json_data=json_data,
                            params=params,
                            authenticated=authenticated,
                            retry_auth=False,
                        )
                    raise BeszelAuthError("Beszel rejected the login credentials or token.")

                if response.status >= 400:
                    detail = await response.text()
                    raise BeszelApiError(
                        f"Beszel API request failed ({response.status}): {detail}"
                    )

                result = await response.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError) as err:
            raise BeszelApiError(f"Cannot connect to Beszel Hub: {err}") from err

        if not isinstance(result, dict):
            raise BeszelApiError("Beszel returned an unexpected response.")
        return result
