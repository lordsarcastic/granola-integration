from abc import ABC, abstractmethod


class AbstractAuthenticator(ABC):
    @abstractmethod
    def get_headers(self) -> dict[str, str]:
        """Return the HTTP headers required for authentication."""
