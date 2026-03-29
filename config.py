"""
Environment Configuration Loader & Validator
Loads variables from .env file and provides defaults with validation.
"""

import os
from typing import Optional, Dict, Any
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

# Load .env file if it exists
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        load_dotenv(env_path, override=False)
        logger.debug(f"Loaded environment from {env_path}")
except ImportError:
    logger.warning("python-dotenv not installed. Install it with: pip install python-dotenv")


class EnvConfig:
    """Environment configuration with defaults and validation."""

    # ─── Upstox API ────────────────────────────────────────────────────────
    UPSTOX_API_KEY: str = os.getenv("UPSTOX_API_KEY", "")
    UPSTOX_API_SECRET: str = os.getenv("UPSTOX_API_SECRET", "")
    UPSTOX_ACCESS_TOKEN: str = os.getenv("UPSTOX_ACCESS_TOKEN", "")
    UPSTOX_REDIRECT_URI: str = os.getenv("UPSTOX_REDIRECT_URI", "http://localhost:8080")

    # ─── Ollama LLM ────────────────────────────────────────────────────────
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.2")
    OLLAMA_TIMEOUT: int = int(os.getenv("OLLAMA_TIMEOUT", "60"))

    # ─── Application Settings ──────────────────────────────────────────────
    DEMO_MODE: bool = os.getenv("DEMO_MODE", "false").lower() in ("true", "1", "yes")
    APP_ENVIRONMENT: str = os.getenv("APP_ENVIRONMENT", "development")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # ─── Streamlit Settings ────────────────────────────────────────────────
    STREAMLIT_SERVER_PORT: int = int(os.getenv("STREAMLIT_SERVER_PORT", "8501"))
    STREAMLIT_SERVER_HEADLESS: bool = os.getenv(
        "STREAMLIT_SERVER_HEADLESS", "false"
    ).lower() in ("true", "1", "yes")

    @classmethod
    def to_dict(cls) -> Dict[str, Any]:
        """Convert config to dictionary (excludes private attributes)."""
        return {
            k: v
            for k, v in cls.__dict__.items()
            if not k.startswith("_") and not callable(v)
        }

    @classmethod
    def validate(cls) -> Dict[str, str]:
        """
        Validate configuration and return warnings/errors.
        Returns: {"warnings": [...], "errors": [...]}
        """
        warnings = []
        errors = []

        # ─ Upstox Configuration ────────────────────────────────
        if not cls.UPSTOX_API_KEY:
            if not cls.DEMO_MODE:
                warnings.append(
                    "⚠️  UPSTOX_API_KEY not set. Set DEMO_MODE=true or provide API credentials."
                )

        if not cls.UPSTOX_API_SECRET:
            if not cls.DEMO_MODE:
                warnings.append(
                    "⚠️  UPSTOX_API_SECRET not set. Set DEMO_MODE=true or provide API credentials."
                )

        if not cls.UPSTOX_ACCESS_TOKEN:
            if not cls.DEMO_MODE:
                warnings.append(
                    "⚠️  UPSTOX_ACCESS_TOKEN not set. Generated tokens expire daily. "
                    "Run: python get_upstox_token.py --api-key YOUR_KEY --api-secret YOUR_SECRET"
                )

        # ─ Ollama Configuration ────────────────────────────────
        if not cls.OLLAMA_BASE_URL:
            errors.append("❌ OLLAMA_BASE_URL is required (default: http://localhost:11434)")

        if not cls.OLLAMA_MODEL:
            errors.append("❌ OLLAMA_MODEL is required (default: llama3.2)")

        if cls.OLLAMA_TIMEOUT < 5:
            warnings.append("⚠️  OLLAMA_TIMEOUT is very low (< 5s). May cause request failures.")

        # ─ Application Settings ────────────────────────────────
        valid_envs = ["development", "staging", "production"]
        if cls.APP_ENVIRONMENT not in valid_envs:
            warnings.append(
                f"⚠️  APP_ENVIRONMENT '{cls.APP_ENVIRONMENT}' not in {valid_envs}"
            )

        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if cls.LOG_LEVEL not in valid_levels:
            warnings.append(f"⚠️  LOG_LEVEL '{cls.LOG_LEVEL}' not in {valid_levels}")

        return {"warnings": warnings, "errors": errors}

    @classmethod
    def print_status(cls) -> None:
        """Print current configuration status."""
        validation = cls.validate()

        print("\n" + "=" * 70)
        print("📋 Environment Configuration Status")
        print("=" * 70)

        print("\n✅ Loaded Configuration:")
        for key, value in cls.to_dict().items():
            # Mask sensitive values
            if any(
                x in key.lower()
                for x in ["secret", "token", "key", "password"]
            ):
                display_value = "***MASKED***" if value else "(not set)"
            else:
                display_value = value

            print(f"   {key:.<40} {display_value}")

        if validation["errors"]:
            print("\n❌ Errors:")
            for error in validation["errors"]:
                print(f"   {error}")

        if validation["warnings"]:
            print("\n⚠️  Warnings:")
            for warning in validation["warnings"]:
                print(f"   {warning}")

        print("\n" + "=" * 70)


if __name__ == "__main__":
    # Print configuration when run directly
    EnvConfig.print_status()
