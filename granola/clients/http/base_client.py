from abc import ABC, abstractmethod
from collections.abc import AsyncGenerator, Collection, Mapping
from typing import Any


class BaseClient(ABC):
    """Generic HTTP and pagination interface for resource exporters."""

    @abstractmethod
    async def send_api_request(
        self,
        endpoint: str,
        method: str = "GET",
        params: Mapping[str, Any] | None = None,
        json_data: Mapping[str, Any] | None = None,
        ignored_status_codes: Collection[int] | None = None,
    ) -> dict[str, Any]:
        """Send one HTTP request and return a JSON object."""

    @abstractmethod
    def send_paginated_request(
        self,
        endpoint: str,
        items_key: str,
        params: Mapping[str, Any] | None = None,
        page_size: int = 30,
    ) -> AsyncGenerator[list[dict[str, Any]], None]:
        """Yield cursor-paginated resource batches."""
