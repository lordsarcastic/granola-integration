from enum import StrEnum


class GranolaEventType(StrEnum):
    NOTE_GENERATED = "note.generated"
    NOTE_REGENERATED = "note.regenerated"
    NOTE_EDITED = "note.edited"
    NOTE_ACCESS_GRANTED = "note.access_granted"


SUPPORTED_NOTE_EVENTS = frozenset(GranolaEventType)
