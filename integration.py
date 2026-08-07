from enum import StrEnum
from typing import Literal

from port_ocean.core.handlers.port_app_config.api import APIPortAppConfig
from port_ocean.core.handlers.port_app_config.models import (
    PortAppConfig,
    ResourceConfig,
    Selector,
)
from port_ocean.core.integrations.base import BaseIntegration
from pydantic.v1 import Field


class ObjectKind(StrEnum):
    NOTE = "note"
    FOLDER = "folder"


class GranolaNoteSelector(Selector):
    page_size: int = Field(
        default=30,
        alias="pageSize",
        ge=1,
        le=30,
        description="Number of notes to request on each Granola API page.",
    )
    created_before: str | None = Field(
        default=None,
        alias="createdBefore",
        description="Return notes created before this ISO 8601 date or time.",
    )
    created_after: str | None = Field(
        default=None,
        alias="createdAfter",
        description="Return notes created after this ISO 8601 date or time.",
    )
    updated_after: str | None = Field(
        default=None,
        alias="updatedAfter",
        description="Return notes updated after this ISO 8601 date or time.",
    )
    folder_id: str | None = Field(
        default=None,
        alias="folderId",
        description="Return notes in this folder and its child folders.",
    )
    include_transcript: bool = Field(
        default=False,
        alias="includeTranscript",
        description="Include full transcripts. This increases response size.",
    )


class GranolaFolderSelector(Selector):
    page_size: int = Field(
        default=30,
        alias="pageSize",
        ge=1,
        le=30,
        description="Number of folders to request on each Granola API page.",
    )


class GranolaNoteResourceConfig(ResourceConfig):
    kind: Literal["note"] = Field(
        description="A Granola meeting note.",
        title="Note",
    )
    selector: GranolaNoteSelector = Field(
        default_factory=lambda: GranolaNoteSelector(query="true"),
        description="Filters and enrichment settings for Granola notes.",
        title="Note selector",
    )


class GranolaFolderResourceConfig(ResourceConfig):
    kind: Literal["folder"] = Field(
        description="A Granola folder.",
        title="Folder",
    )
    selector: GranolaFolderSelector = Field(
        default_factory=lambda: GranolaFolderSelector(query="true"),
        description="Pagination settings for Granola folders.",
        title="Folder selector",
    )


class GranolaPortAppConfig(PortAppConfig):
    resources: list[GranolaNoteResourceConfig | GranolaFolderResourceConfig] = Field(
        default_factory=list,
        description="Granola resources to synchronize.",
        title="Resources",
    )  # type: ignore[assignment]


class GranolaIntegration(BaseIntegration):
    class AppConfigHandlerClass(APIPortAppConfig):
        CONFIG_CLASS = GranolaPortAppConfig
