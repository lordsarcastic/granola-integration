from typing import cast

import httpx
from loguru import logger
from port_ocean.context.ocean import ocean
from port_ocean.core.handlers.port_app_config.models import ResourceConfig
from port_ocean.core.handlers.webhook.abstract_webhook_processor import (
    AbstractWebhookProcessor,
)
from port_ocean.core.handlers.webhook.webhook_event import (
    EventHeaders,
    EventPayload,
    WebhookEvent,
    WebhookEventRawResults,
)

from granola.clients.client_factory import ClientFactory
from granola.core.exporters.note_exporter import NoteExporter
from granola.webhook.events import SUPPORTED_NOTE_EVENTS
from granola.webhook.signing import verify_standard_webhook_signature
from integration import GranolaNoteResourceConfig, ObjectKind


class NoteWebhookProcessor(AbstractWebhookProcessor):
    """Process Granola note live events."""

    def validate_webhook_setup(self) -> bool:
        return bool(ocean.integration_config.get("webhook_signing_secret"))

    async def authenticate(self, payload: EventPayload, headers: EventHeaders) -> bool:
        signing_secret = str(ocean.integration_config.get("webhook_signing_secret", ""))
        if not signing_secret:
            logger.error("Granola webhook signing secret is not configured")
            return False

        request = self.event._original_request
        if request is None:
            logger.error("The raw Granola webhook request is not available")
            return False

        raw_body = await request.body()
        is_valid = verify_standard_webhook_signature(
            headers=headers,
            raw_body=raw_body,
            signing_secret=signing_secret,
        )
        if not is_valid:
            logger.warning("Granola webhook signature verification failed")
        return is_valid

    async def validate_payload(self, payload: EventPayload) -> bool:
        return bool(
            payload.get("event_id")
            and payload.get("event_type") in SUPPORTED_NOTE_EVENTS
            and payload.get("note_id")
            and payload.get("occurred_at")
        )

    async def should_process_event(self, event: WebhookEvent) -> bool:
        return event.payload.get("event_type") in SUPPORTED_NOTE_EVENTS

    async def get_matching_kinds(self, event: WebhookEvent) -> list[str]:
        return [ObjectKind.NOTE]

    async def handle_event(
        self, payload: EventPayload, resource_config: ResourceConfig
    ) -> WebhookEventRawResults:
        note_id = str(payload["note_id"])
        config = cast(GranolaNoteResourceConfig, resource_config)
        note = await NoteExporter(ClientFactory.get_client()).get_single_resource(
            note_id,
            include_transcript=config.selector.include_transcript,
        )

        if note is None:
            logger.info(
                "The Granola note is not available after the webhook event",
                note_id=note_id,
            )

        return WebhookEventRawResults(
            updated_raw_results=[note] if note else [],
            deleted_raw_results=[],
        )

    def should_retry(self, error: Exception) -> bool:
        if isinstance(error, httpx.HTTPStatusError):
            status_code = error.response.status_code
            return status_code == 429 or status_code >= 500
        return super().should_retry(error)
