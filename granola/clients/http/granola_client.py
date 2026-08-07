import asyncio
from collections.abc import AsyncGenerator, Collection, Mapping
from typing import Any
from urllib.parse import urlparse

import httpx
from loguru import logger
from port_ocean.utils import http_async_client

from granola.clients.auth.abstract_authenticator import AbstractAuthenticator
from granola.clients.http.base_client import BaseClient
from granola.clients.rate_limiter import SustainedRateLimiter
from granola.helpers.exceptions import (
    GranolaAuthenticationError,
    GranolaPaginationError,
    GranolaPermissionError,
    GranolaResponseError,
)

DEFAULT_REQUESTS_PER_SECOND = 5
DEFAULT_MAX_RETRIES = 3


class GranolaClient(BaseClient):
    def __init__(
        self,
        base_url: str,
        authenticator: AbstractAuthenticator,
        requests_per_second: float = DEFAULT_REQUESTS_PER_SECOND,
        max_retries: int = DEFAULT_MAX_RETRIES,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._authenticator = authenticator
        self._rate_limiter = SustainedRateLimiter(requests_per_second)
        self._max_retries = max_retries

    async def send_api_request(
        self,
        endpoint: str,
        method: str = "GET",
        params: Mapping[str, Any] | None = None,
        json_data: Mapping[str, Any] | None = None,
        ignored_status_codes: Collection[int] | None = None,
    ) -> dict[str, Any]:
        url = self._build_url(endpoint)
        ignored = set(ignored_status_codes or ())

        for attempt in range(self._max_retries + 1):
            await self._rate_limiter.wait()
            response = await http_async_client.request(
                method=method,
                url=url,
                params=dict(params) if params else None,
                json=dict(json_data) if json_data else None,
                headers=self._authenticator.get_headers(),
                timeout=30.0,
            )

            if response.status_code in ignored:
                return {}
            if response.status_code == 401:
                raise GranolaAuthenticationError(
                    "Granola rejected the API key. Verify that it is active."
                )
            if response.status_code == 403:
                raise GranolaPermissionError(
                    "Granola denied access. Add the required personal or public "
                    "note scope to the API key."
                )
            if self._is_retryable(response.status_code) and attempt < self._max_retries:
                delay = self._retry_delay(response, attempt)
                logger.warning(
                    "Granola API request will be retried",
                    status_code=response.status_code,
                    retry_in_seconds=delay,
                    endpoint=endpoint,
                )
                await asyncio.sleep(delay)
                continue

            response.raise_for_status()
            if response.status_code == httpx.codes.NO_CONTENT:
                return {}

            payload = response.json()
            if not isinstance(payload, dict):
                raise GranolaResponseError(
                    f"Granola returned a non-object response for {endpoint}"
                )
            return payload

        raise GranolaResponseError(f"Granola request failed for {endpoint}")

    async def send_paginated_request(
        self,
        endpoint: str,
        items_key: str,
        params: Mapping[str, Any] | None = None,
        page_size: int = 30,
    ) -> AsyncGenerator[list[dict[str, Any]], None]:
        request_params = dict(params or {})
        request_params["page_size"] = page_size
        cursor: str | None = None
        seen_cursors: set[str] = set()

        while True:
            if cursor:
                request_params["cursor"] = cursor

            response = await self.send_api_request(endpoint, params=request_params)
            items = response.get(items_key)
            if not isinstance(items, list) or not all(
                isinstance(item, dict) for item in items
            ):
                raise GranolaResponseError(
                    f"Granola response field '{items_key}' must be a list of objects"
                )
            if items:
                yield items

            if not response.get("hasMore", False):
                return

            next_cursor = response.get("cursor")
            if not isinstance(next_cursor, str) or not next_cursor:
                raise GranolaPaginationError(
                    "Granola returned hasMore=true without a cursor"
                )
            if next_cursor in seen_cursors:
                raise GranolaPaginationError(
                    "Granola returned the same pagination cursor more than once"
                )

            seen_cursors.add(next_cursor)
            cursor = next_cursor

    def _build_url(self, endpoint: str) -> str:
        if urlparse(endpoint).scheme:
            return endpoint
        return f"{self._base_url}/{endpoint.lstrip('/')}"

    @staticmethod
    def _is_retryable(status_code: int) -> bool:
        return status_code == 429 or status_code >= 500

    @staticmethod
    def _retry_delay(response: httpx.Response, attempt: int) -> float:
        retry_after = response.headers.get("Retry-After")
        if retry_after:
            try:
                return max(float(retry_after), 0.0)
            except ValueError:
                pass
        return float(2**attempt)
