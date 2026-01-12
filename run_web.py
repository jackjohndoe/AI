#!/usr/bin/env python3
"""Web server entry point for MIDE."""

from web.app import app
from mide.config import Config

if __name__ == "__main__":
    # Validate API keys
    is_valid, error = Config.validate_api_keys()
    if not is_valid:
        print(f"Configuration Error: {error}")
        print("Please set your API keys in .env file or environment variables")
    else:
        app.run(
            host=Config.WEB_HOST,
            port=Config.WEB_PORT,
            debug=Config.DEBUG
        )


