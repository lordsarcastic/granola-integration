class GranolaError(Exception):
    """Base error for Granola integration failures."""


class GranolaAuthenticationError(GranolaError):
    """The Granola API key is missing, invalid, or revoked."""


class GranolaPermissionError(GranolaError):
    """The Granola API key cannot access the requested data."""


class GranolaResponseError(GranolaError):
    """The Granola API returned an unexpected response shape."""


class GranolaPaginationError(GranolaResponseError):
    """The Granola API returned invalid cursor pagination data."""
