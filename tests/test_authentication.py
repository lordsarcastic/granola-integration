import pytest

from granola.clients.auth.bearer_authenticator import BearerAuthenticator


def test_bearer_authenticator_returns_required_headers() -> None:
    authenticator = BearerAuthenticator("test-key")

    assert authenticator.get_headers() == {
        "Authorization": "Bearer test-key",
        "Accept": "application/json",
    }


def test_bearer_authenticator_rejects_empty_key() -> None:
    with pytest.raises(ValueError, match="must not be empty"):
        BearerAuthenticator("  ")
