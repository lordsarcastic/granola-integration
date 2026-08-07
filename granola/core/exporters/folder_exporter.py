from collections.abc import AsyncGenerator
from typing import Any

from port_ocean.core.ocean_types import RAW_ITEM

from granola.clients.http.granola_client import GranolaClient
from granola.core.exporters.abstract_exporter import AbstractExporter
from granola.core.options import FolderExportOptions

FOLDERS_ENDPOINT = "/v1/folders"
DEFAULT_PAGE_SIZE = 30


class FolderExporter(AbstractExporter[GranolaClient, FolderExportOptions]):
    async def get_paginated_resources(
        self, options: FolderExportOptions
    ) -> AsyncGenerator[list[RAW_ITEM], None]:
        async for folders in self.client.send_paginated_request(
            FOLDERS_ENDPOINT,
            items_key="folders",
            page_size=options.get("page_size", DEFAULT_PAGE_SIZE),
        ):
            yield folders

    async def get_single_resource(
        self, resource_id: str, **options: Any
    ) -> RAW_ITEM | None:
        # Granola does not provide a Get Folder endpoint.
        return None
