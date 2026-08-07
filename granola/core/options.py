from typing import TypedDict


class NoteExportOptions(TypedDict, total=False):
    page_size: int
    created_before: str | None
    created_after: str | None
    updated_after: str | None
    folder_id: str | None
    include_transcript: bool


class FolderExportOptions(TypedDict, total=False):
    page_size: int
