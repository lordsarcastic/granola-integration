from unittest.mock import AsyncMock, MagicMock

from granola.core.exporters.folder_exporter import FolderExporter
from granola.core.exporters.note_exporter import NoteExporter


async def test_note_exporter_enriches_list_results() -> None:
    client = MagicMock()

    async def pages(*args: object, **kwargs: object) -> object:
        yield [{"id": "note_1", "title": "Meeting"}]

    client.send_paginated_request = pages
    client.send_api_request = AsyncMock(
        return_value={"id": "note_1", "title": "Meeting", "transcript": []}
    )

    batches = [
        batch
        async for batch in NoteExporter(client).get_paginated_resources(
            {"page_size": 20, "include_transcript": True}
        )
    ]

    assert batches == [[{"id": "note_1", "title": "Meeting", "transcript": []}]]
    client.send_api_request.assert_awaited_once_with(
        "/v1/notes/note_1",
        params={"include": "transcript"},
        ignored_status_codes={404},
    )


async def test_note_exporter_passes_documented_filters() -> None:
    client = MagicMock()
    captured: dict[str, object] = {}

    async def pages(*args: object, **kwargs: object) -> object:
        captured.update(kwargs)
        if False:
            yield []

    client.send_paginated_request = pages

    result = [
        batch
        async for batch in NoteExporter(client).get_paginated_resources(
            {
                "created_after": "2026-01-01T00:00:00Z",
                "folder_id": "folder_1",
            }
        )
    ]

    assert result == []
    assert captured["params"] == {
        "created_after": "2026-01-01T00:00:00Z",
        "folder_id": "folder_1",
    }


async def test_folder_exporter_returns_pages_without_extra_requests() -> None:
    client = MagicMock()

    async def pages(*args: object, **kwargs: object) -> object:
        yield [{"id": "folder_1", "name": "Sales"}]

    client.send_paginated_request = pages
    batches = [
        batch
        async for batch in FolderExporter(client).get_paginated_resources(
            {"page_size": 10}
        )
    ]

    assert batches == [[{"id": "folder_1", "name": "Sales"}]]
