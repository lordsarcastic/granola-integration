from granola.clients.auth.abstract_authenticator import AbstractAuthenticator


class BearerAuthenticator(AbstractAuthenticator):
    def __init__(self, api_key: str) -> None:
        if not api_key.strip():
            raise ValueError("granolaApiKey must not be empty")
        self._api_key = api_key

    def get_headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._api_key}",
            "Accept": "application/json",
        }
