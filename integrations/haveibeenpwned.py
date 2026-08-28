import asyncio
import logging
import os
from typing import Dict, Any

import requests

MODULE_NAME = "haveibeenpwned"
SUPPORTED_INPUT_TYPES = ["email", "username"]
DESCRIPTION = "Have I Been Pwned breach intelligence"
VERSION = "1.0.0"
ENABLED = True

logger = logging.getLogger(__name__)


def _query_hibp(target: str, api_key: str) -> Dict[str, Any]:
    headers = {"User-Agent": "The Third Eye OSINT"}
    if api_key:
        headers["hibp-api-key"] = api_key

    url = f"https://haveibeenpwned.com/api/v3/breachedaccount/{target}"
    response = requests.get(url, headers=headers, params={"truncateResponse": "false"}, timeout=30)

    if response.status_code == 404:
        return {"breaches": []}

    response.raise_for_status()
    return response.json()


async def run(target: str, config) -> Dict[str, Any]:
    api_key = config.api.haveibeenpwned_api_key or os.getenv("HIBP_API_KEY")
    try:
        result = await asyncio.to_thread(_query_hibp, target, api_key)
        return {
            "module": MODULE_NAME,
            "status": "success",
            "data": result,
            "confidence": 0.8,
            "type": "pwned_account",
        }
    except requests.HTTPError as exc:
        logger.warning("HIBP request failed: %s", exc)
        return {
            "module": MODULE_NAME,
            "status": "failed",
            "data": {"error": str(exc), "http_status": exc.response.status_code if exc.response else None},
            "confidence": 0.2,
        }
    except Exception as exc:
        logger.exception("Have I Been Pwned integration failed")
        return {
            "module": MODULE_NAME,
            "status": "failed",
            "data": {"error": str(exc)},
            "confidence": 0.1,
        }
