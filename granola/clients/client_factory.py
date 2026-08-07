from port_ocean.context.ocean import ocean

from granola.clients.auth.bearer_authenticator import BearerAuthenticator
from granola.clients.http.granola_client import GranolaClient

DEFAULT_GRANOLA_API_HOST = "https://public-api.granola.ai"


class ClientFactory:
    _client: GranolaClient | None = None

    @classmethod
    def get_client(cls) -> GranolaClient:
        if cls._client is None:
            api_key = str(ocean.integration_config["granola_api_key"])
            base_url = str(
                ocean.integration_config.get(
                    "granola_api_host", DEFAULT_GRANOLA_API_HOST
                )
            )
            cls._client = GranolaClient(
                base_url=base_url,
                authenticator=BearerAuthenticator(api_key),
            )
        return cls._client

    @classmethod
    def clear(cls) -> None:
        cls._client = None
