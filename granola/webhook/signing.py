import base64
import binascii
import hashlib
import hmac
import time
from collections.abc import Mapping

WEBHOOK_SECRET_PREFIX = "whsec_"
DEFAULT_TIMESTAMP_TOLERANCE_SECONDS = 300


def verify_standard_webhook_signature(
    headers: Mapping[str, str],
    raw_body: bytes,
    signing_secret: str,
    *,
    current_timestamp: int | None = None,
    timestamp_tolerance_seconds: int = DEFAULT_TIMESTAMP_TOLERANCE_SECONDS,
) -> bool:
    """Verify a Granola Standard Webhooks signature."""
    normalized_headers = {key.lower(): value for key, value in headers.items()}
    webhook_id = normalized_headers.get("webhook-id")
    timestamp_value = normalized_headers.get("webhook-timestamp")
    signature_value = normalized_headers.get("webhook-signature")

    if not webhook_id or not timestamp_value or not signature_value:
        return False
    if not signing_secret.startswith(WEBHOOK_SECRET_PREFIX):
        return False

    try:
        timestamp = int(timestamp_value)
    except ValueError:
        return False

    now = int(time.time()) if current_timestamp is None else current_timestamp
    if abs(now - timestamp) > timestamp_tolerance_seconds:
        return False

    try:
        key = base64.b64decode(
            signing_secret.removeprefix(WEBHOOK_SECRET_PREFIX), validate=True
        )
    except (binascii.Error, ValueError):
        return False

    signed_content = f"{webhook_id}.{timestamp_value}.".encode() + raw_body
    expected_signature = hmac.new(key, signed_content, hashlib.sha256).digest()

    for versioned_signature in signature_value.split():
        try:
            version, encoded_signature = versioned_signature.split(",", maxsplit=1)
            if version != "v1":
                continue
            supplied_signature = base64.b64decode(encoded_signature, validate=True)
        except (binascii.Error, ValueError):
            continue

        if hmac.compare_digest(supplied_signature, expected_signature):
            return True

    return False
