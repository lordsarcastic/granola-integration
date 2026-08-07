import base64
import hashlib
import hmac

from granola.webhook.signing import verify_standard_webhook_signature

NOW = 1_786_089_600
WEBHOOK_ID = "msg_123"
RAW_BODY = b'{"event_type":"note.generated","note_id":"note_1"}'
KEY = b"a-secure-test-key"
SECRET = f"whsec_{base64.b64encode(KEY).decode()}"


def _headers(timestamp: int = NOW) -> dict[str, str]:
    signed_content = f"{WEBHOOK_ID}.{timestamp}.".encode() + RAW_BODY
    signature = base64.b64encode(
        hmac.new(KEY, signed_content, hashlib.sha256).digest()
    ).decode()
    return {
        "webhook-id": WEBHOOK_ID,
        "webhook-timestamp": str(timestamp),
        "webhook-signature": f"v1,{signature}",
    }


def test_valid_signature_is_accepted() -> None:
    assert verify_standard_webhook_signature(
        _headers(), RAW_BODY, SECRET, current_timestamp=NOW
    )


def test_rotated_signature_list_is_supported() -> None:
    headers = _headers()
    headers["webhook-signature"] = "v1,aW52YWxpZA== " + headers["webhook-signature"]

    assert verify_standard_webhook_signature(
        headers, RAW_BODY, SECRET, current_timestamp=NOW
    )


def test_modified_body_is_rejected() -> None:
    assert not verify_standard_webhook_signature(
        _headers(), b"{}", SECRET, current_timestamp=NOW
    )


def test_stale_message_is_rejected() -> None:
    assert not verify_standard_webhook_signature(
        _headers(NOW - 301), RAW_BODY, SECRET, current_timestamp=NOW
    )


def test_missing_header_is_rejected() -> None:
    headers = _headers()
    del headers["webhook-id"]

    assert not verify_standard_webhook_signature(
        headers, RAW_BODY, SECRET, current_timestamp=NOW
    )


def test_invalid_secret_is_rejected() -> None:
    assert not verify_standard_webhook_signature(
        _headers(), RAW_BODY, "not-a-webhook-secret", current_timestamp=NOW
    )
