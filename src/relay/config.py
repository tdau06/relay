"""Settings, read from environment variables."""

import os

# Matches compose.yaml. These credentials only work on your own machine.
DEFAULT_DATABASE_URL = "postgresql://relay:relay@localhost:5433/relay"


def database_url() -> str:
    return os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL)
