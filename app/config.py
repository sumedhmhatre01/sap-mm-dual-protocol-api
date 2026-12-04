import os
from pathlib import Path

from dotenv import load_dotenv

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from the root .env file
load_dotenv(BASE_DIR / ".env")


class Settings:

    # Application information
    APP_NAME: str = os.getenv("APP_NAME", "SAP MM Dual Protocol API")

    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")

    # Environment configuration
    APP_ENV: str = os.getenv("APP_ENV", "development")

    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"

    # API security configuration
    API_KEY: str = os.getenv("API_KEY", "")

    # Logging configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").upper()

    # API route prefixes
    API_PREFIX: str = "/api/v1"

    ODATA_PREFIX: str = "/odata/v2"

    # Project directories
    DATA_DIR: Path = BASE_DIR / "data"

    TEST_DIR: Path = BASE_DIR / "tests"


# Create settings instance
settings = Settings()
