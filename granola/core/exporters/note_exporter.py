from collections.abc import AsyncGenerator

from loguru import logger
from port_ocean.core.ocean_types import RAW_ITEM

from granola.clients.http.granola_client import GranolaClient
from granola.core.exporters.abstract_exporter import AbstractExporter
from granola.core.options import NoteExportOptions

NOTES_ENDPOINT = "/v1/notes"
DEFAULT_PAGE_SIZE = 30


class NoteExporter(AbstractExporter[GranolaClient, NoteExportOptions]):
    async def validate_connection(self) -> None:
        await self.client.send_api_request(
            NOTES_ENDPOINT,
            params={"page_size": 1},
        )
        logger.info("Granola API connection validated")

    async def get_paginated_resources(
        self, options: NoteExportOptions
    ) -> AsyncGenerator[list[RAW_ITEM], None]:
        page_size = options.get("page_size", DEFAULT_PAGE_SIZE)
        include_transcript = options.get("include_transcript", False)
        params = {
            api_name: value
            for api_name, value in (
                ("created_before", options.get("created_before")),
                ("created_after", options.get("created_after")),
                ("updated_after", options.get("updated_after")),
                ("folder_id", options.get("folder_id")),
            )
            if value is not None
        }

        async for notes in self.client.send_paginated_request(
            NOTES_ENDPOINT,
            items_key="notes",
            params=params,
            page_size=page_size,
        ):
            enriched_notes: list[RAW_ITEM] = []
            for note in notes:
                note_id = note.get("id")
                if not isinstance(note_id, str) or not note_id:
                    logger.warning("Skipping Granola note without a valid ID")
                    continue

                detailed_note = await self.get_single_resource(
                    note_id,
                    include_transcript=include_transcript,
                )
                if detailed_note is None:
                    logger.warning(
                        "Granola note was not available during detail enrichment",
                        note_id=note_id,
                    )
                    continue
                enriched_notes.append(detailed_note)

            if enriched_notes:
                yield enriched_notes

    async def get_single_resource(
        self,
        resource_id: str,
        **options: object,
    ) -> RAW_ITEM | None:
        params = (
            {"include": "transcript"}
            if bool(options.get("include_transcript", False))
            else None
        )
        note = await self.client.send_api_request(
            f"{NOTES_ENDPOINT}/{resource_id}",
            params=params,
            ignored_status_codes={404},
        )
        return note or None
