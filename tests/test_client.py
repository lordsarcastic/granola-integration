from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from granola.clients.auth.bearer_authenticator import BearerAuthenticator
from granola.clients.http.granola_client import GranolaClient
from granola.helpers.exceptions import (
    GranolaAuthenticationError,
    GranolaPaginationError,
)


def _response(status_code: int, payload: object) -> httpx.Response:
    return httpx.Response(
        status_code,
        json=payload,
        request=httpx.Request("GET", "https://public-api.granola.ai/v1/notes"),
    )


@pytest.fixture
def client() -> GranolaClient:
    value = GranolaClient(
        "https://public-api.granola.ai/",
        BearerAuthenticator("test-key"),
        requests_per_second=1_000_000,
    )
    value._rate_limiter.wait = AsyncMock()  # type: ignore[method-assign]
    return value


async def test_send_api_request_uses_auth_and_base_url(
    client: GranolaClient,
) -> None:
    request = AsyncMock(return_value=_response(200, {"notes": []}))
    http_client = MagicMock(request=request)

    with patch("granola.clients.http.granola_client.http_async_client", http_client):
        result = await client.send_api_request("/v1/notes", params={"page_size": 30})

    assert result == {"notes": []}
    request.assert_awaited_once_with(
        method="GET",
        url="https://public-api.granola.ai/v1/notes",
        params={"page_size": 30},
        json=None,
        headers={
            "Authorization": "Bearer test-key",
            "Accept": "application/json",
        },
        timeout=30.0,
    )


async def test_send_api_request_raises_clear_authentication_error(
    client: GranolaClient,
) -> None:
    request = AsyncMock(return_value=_response(401, {"error": "unauthorized"}))
    with (
        patch(
            "granola.clients.http.granola_client.http_async_client",
            MagicMock(request=request),
        ),
        pytest.raises(GranolaAuthenticationError),
    ):
        await client.send_api_request("/v1/notes")


async def test_send_api_request_retries_rate_limit(client: GranolaClient) -> None:
    request = AsyncMock(
        side_effect=[
            httpx.Response(
                429,
                json={"error": "rate limited"},
                headers={"Retry-After": "0"},
                request=httpx.Request("GET", "https://example.test"),
            ),
            _response(200, {"notes": []}),
        ]
    )
    http_client = MagicMock(request=request)

    with (
        patch("granola.clients.http.granola_client.http_async_client", http_client),
        patch("granola.clients.http.granola_client.asyncio.sleep", AsyncMock()),
    ):
        result = await client.send_api_request("/v1/notes")

    assert result == {"notes": []}
    assert request.await_count == 2


async def test_send_paginated_request_uses_returned_cursor(
    client: GranolaClient,
) -> None:
    client.send_api_request = AsyncMock(  # type: ignore[method-assign]
        side_effect=[
            {"notes": [{"id": "1"}], "hasMore": True, "cursor": "next"},
            {"notes": [{"id": "2"}], "hasMore": False, "cursor": None},
        ]
    )

    pages = [
        page
        async for page in client.send_paginated_request(
            "/v1/notes", items_key="notes", page_size=30
        )
    ]

    assert pages == [[{"id": "1"}], [{"id": "2"}]]
    assert client.send_api_request.await_args_list[1].kwargs["params"] == {
        "page_size": 30,
        "cursor": "next",
    }


async def test_pagination_requires_cursor_when_more_pages_exist(
    client: GranolaClient,
) -> None:
    client.send_api_request = AsyncMock(  # type: ignore[method-assign]
        return_value={"notes": [], "hasMore": True}
    )

    with pytest.raises(GranolaPaginationError, match="without a cursor"):
        async for _ in client.send_paginated_request("/v1/notes", items_key="notes"):
            pass
