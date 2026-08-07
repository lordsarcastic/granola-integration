from abc import ABC, abstractmethod
from collections.abc import AsyncGenerator
from typing import Any, Generic, TypeVar

from port_ocean.core.ocean_types import RAW_ITEM

ClientType = TypeVar("ClientType")
OptionsType = TypeVar("OptionsType")


class AbstractExporter(ABC, Generic[ClientType, OptionsType]):
    def __init__(self, client: ClientType) -> None:
        self.client = client

    @abstractmethod
    def get_paginated_resources(
        self, options: OptionsType
    ) -> AsyncGenerator[list[RAW_ITEM], None]:
        """Yield resource batches."""

    @abstractmethod
    async def get_single_resource(
        self, resource_id: str, **options: Any
    ) -> RAW_ITEM | None:
        """Return one resource when the source API supports it."""
