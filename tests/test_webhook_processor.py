import base64
import hashlib
import hmac
import json
import time
from unittest.mock import AsyncMock, MagicMock, patch

from port_ocean.core.handlers.webhook.webhook_event import (
    WebhookEvent,
    WebhookRequestAdapter,
)

from granola.webhook.webhook_processors.note_webhook_processor import (
    NoteWebhookProcessor,
)


def _payload() -> dict[str, str]:
    return {
        "event_id": "event_1",
        "event_type": "note.generated",
        "note_id": "note_1",
        "occurred_at": "2026-08-07T12:00:00Z",
    }


def _signed_event(secret: str) -> WebhookEvent:
    payload = _payload()
    raw_body = json.dumps(payload, separators=(",", ":")).encode()
    timestamp = str(int(time.time()))
    webhook_id = "webhook_1"
    key = base64.b64decode(secret.removeprefix("whsec_"))
    signature = base64.b64encode(
        hmac.new(
            key,
            f"{webhook_id}.{timestamp}.".encode() + raw_body,
            hashlib.sha256,
        ).digest()
    ).decode()
    headers = {
        "webhook-id": webhook_id,
        "webhook-timestamp": timestamp,
        "webhook-signature": f"v1,{signature}",
    }
    return WebhookEvent(
        trace_id="trace_1",
        payload=payload,
        headers=headers,
        original_request=WebhookRequestAdapter(raw_body, headers),
    )


async def test_webhook_authenticates_valid_signature() -> None:
    secret = f"whsec_{base64.b64encode(b'test-secret').decode()}"
    event = _signed_event(secret)
    processor = NoteWebhookProcessor(event)
    mock_ocean = MagicMock()
    mock_ocean.integration_config = {"webhook_signing_secret": secret}

    with patch(
        "granola.webhook.webhook_processors.note_webhook_processor.ocean",
        mock_ocean,
    ):
        assert await processor.authenticate(event.payload, event.headers)


async def test_webhook_rejects_missing_signing_secret() -> None:
    secret = f"whsec_{base64.b64encode(b'test-secret').decode()}"
    event = _signed_event(secret)
    processor = NoteWebhookProcessor(event)
    mock_ocean = MagicMock()
    mock_ocean.integration_config = {}

    with patch(
        "granola.webhook.webhook_processors.note_webhook_processor.ocean",
        mock_ocean,
    ):
        assert not await processor.authenticate(event.payload, event.headers)


async def test_webhook_routes_only_supported_note_events() -> None:
    secret = f"whsec_{base64.b64encode(b'test-secret').decode()}"
    event = _signed_event(secret)
    processor = NoteWebhookProcessor(event)

    assert await processor.validate_payload(event.payload)
    assert await processor.should_process_event(event)
    assert await processor.get_matching_kinds(event) == ["note"]

    event.payload["event_type"] = "note.deleted"
    assert not await processor.validate_payload(event.payload)
    assert not await processor.should_process_event(event)


async def test_webhook_fetches_full_note() -> None:
    secret = f"whsec_{base64.b64encode(b'test-secret').decode()}"
    event = _signed_event(secret)
    processor = NoteWebhookProcessor(event)
    exporter = MagicMock()
    exporter.get_single_resource = AsyncMock(return_value={"id": "note_1"})
    resource_config = MagicMock()
    resource_config.selector.include_transcript = True

    with (
        patch(
            "granola.webhook.webhook_processors.note_webhook_processor.NoteExporter",
            return_value=exporter,
        ),
        patch(
            "granola.webhook.webhook_processors.note_webhook_processor.ClientFactory.get_client",
            return_value=MagicMock(),
        ),
    ):
        results = await processor.handle_event(event.payload, resource_config)

    assert results.updated_raw_results == [{"id": "note_1"}]
    assert results.deleted_raw_results == []
    exporter.get_single_resource.assert_awaited_once_with(
        "note_1", include_transcript=True
    )
