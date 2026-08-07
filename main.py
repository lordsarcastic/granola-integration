from typing import cast

from loguru import logger
from port_ocean.context.event import event
from port_ocean.context.ocean import ocean
from port_ocean.core.ocean_types import ASYNC_GENERATOR_RESYNC_TYPE

from granola.clients.client_factory import ClientFactory
from granola.core.exporters.folder_exporter import FolderExporter
from granola.core.exporters.note_exporter import NoteExporter
from granola.core.options import FolderExportOptions, NoteExportOptions
from granola.webhook.registry import register_live_events_webhooks
from integration import (
    GranolaFolderResourceConfig,
    GranolaNoteResourceConfig,
    ObjectKind,
)


@ocean.on_resync(ObjectKind.NOTE)
async def on_resync_notes(kind: str) -> ASYNC_GENERATOR_RESYNC_TYPE:
    resource_config = cast(GranolaNoteResourceConfig, event.resource_config)
    selector = resource_config.selector
    options = NoteExportOptions(
        page_size=selector.page_size,
        created_before=selector.created_before,
        created_after=selector.created_after,
        updated_after=selector.updated_after,
        folder_id=selector.folder_id,
        include_transcript=selector.include_transcript,
    )

    exporter = NoteExporter(ClientFactory.get_client())
    async for batch in exporter.get_paginated_resources(options):
        if batch:
            yield batch


@ocean.on_resync(ObjectKind.FOLDER)
async def on_resync_folders(kind: str) -> ASYNC_GENERATOR_RESYNC_TYPE:
    resource_config = cast(GranolaFolderResourceConfig, event.resource_config)
    options = FolderExportOptions(page_size=resource_config.selector.page_size)

    exporter = FolderExporter(ClientFactory.get_client())
    async for batch in exporter.get_paginated_resources(options):
        if batch:
            yield batch


@ocean.on_start()
async def on_start() -> None:
    logger.info("Starting Granola integration")
    await NoteExporter(ClientFactory.get_client()).validate_connection()


register_live_events_webhooks()
