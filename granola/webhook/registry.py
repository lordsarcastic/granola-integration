from port_ocean.context.ocean import ocean

from granola.webhook.webhook_processors.note_webhook_processor import (
    NoteWebhookProcessor,
)

WEBHOOK_PATH = "/webhook"


def register_live_events_webhooks() -> None:
    ocean.add_webhook_processor(WEBHOOK_PATH, NoteWebhookProcessor)
