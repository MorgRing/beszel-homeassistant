"""Tests for the Beszel API client."""

from __future__ import annotations

from typing import Any

import pytest

from custom_components.beszel.api import (
    BeszelApiClient,
    BeszelApiError,
    BeszelAuthError,
)


class FakeResponse:
    """Minimal asynchronous response used by the API tests."""

    def __init__(self, status: int, data: dict[str, Any] | None = None) -> None:
        self.status = status
        self._data = data or {}

    async def __aenter__(self) -> FakeResponse:
        return self

    async def __aexit__(self, *args: Any) -> None:
        return None

    async def json(self, content_type: str | None = None) -> dict[str, Any]:
        return self._data

    async def text(self) -> str:
        return "request rejected"


class FakeSession:
    """Return queued responses and remember outgoing requests."""

    def __init__(self, responses: list[FakeResponse]) -> None:
        self.responses = responses
        self.requests: list[dict[str, Any]] = []

    def request(
        self,
        method: str,
        url: str,
        **kwargs: Any,
    ) -> FakeResponse:
        self.requests.append({"method": method, "url": url, **kwargs})
        return self.responses.pop(0)


@pytest.mark.asyncio
async def test_authenticate_stores_token() -> None:
    session = FakeSession([FakeResponse(200, {"token": "fake-token"})])
    client = BeszelApiClient("http://beszel.local", "test-user", "test-password", session)

    await client.authenticate()

    assert client._token == "fake-token"
    assert session.requests[0]["url"] == (
        "http://beszel.local/api/collections/users/auth-with-password"
    )
    assert session.requests[0]["json"] == {
        "identity": "test-user",
        "password": "test-password",
    }


@pytest.mark.asyncio
async def test_get_systems_uses_bearer_token() -> None:
    session = FakeSession(
        [
            FakeResponse(200, {"token": "fake-token"}),
            FakeResponse(200, {"items": [{"id": "system-1", "name": "Test server"}]}),
        ]
    )
    client = BeszelApiClient("http://beszel.local", "test-user", "test-password", session)

    await client.authenticate()
    systems = await client.get_systems()

    assert systems == [{"id": "system-1", "name": "Test server"}]
    assert session.requests[1]["headers"]["Authorization"] == "fake-token"


@pytest.mark.asyncio
async def test_get_latest_system_stats_builds_query() -> None:
    session = FakeSession(
        [
            FakeResponse(200, {"token": "fake-token"}),
            FakeResponse(200, {"items": [{"cpu": 12.5}]}),
        ]
    )
    client = BeszelApiClient("http://beszel.local", "test-user", "test-password", session)

    await client.authenticate()
    stats = await client.get_latest_system_stats("system-1")

    assert stats == {"cpu": 12.5}
    assert session.requests[1]["params"] == {
        "filter": 'system = "system-1" && type = "1m"',
        "sort": "-created",
        "page": 1,
        "perPage": 1,
    }


@pytest.mark.asyncio
async def test_expired_token_is_refreshed_once() -> None:
    session = FakeSession(
        [
            FakeResponse(200, {"token": "old-token"}),
            FakeResponse(401),
            FakeResponse(200, {"token": "new-token"}),
            FakeResponse(200, {"items": []}),
        ]
    )
    client = BeszelApiClient("http://beszel.local", "test-user", "test-password", session)

    await client.authenticate()
    systems = await client.get_systems()

    assert systems == []
    assert client._token == "new-token"
    assert session.requests[3]["headers"]["Authorization"] == "new-token"


@pytest.mark.asyncio
async def test_invalid_credentials_raise_auth_error() -> None:
    session = FakeSession([FakeResponse(401)])
    client = BeszelApiClient("http://beszel.local", "test-user", "wrong-password", session)

    with pytest.raises(BeszelAuthError):
        await client.authenticate()


@pytest.mark.asyncio
async def test_server_error_raises_api_error() -> None:
    session = FakeSession(
        [
            FakeResponse(200, {"token": "fake-token"}),
            FakeResponse(503),
        ]
    )
    client = BeszelApiClient("http://beszel.local", "test-user", "test-password", session)

    await client.authenticate()
    with pytest.raises(BeszelApiError, match="503"):
        await client.get_systems()
