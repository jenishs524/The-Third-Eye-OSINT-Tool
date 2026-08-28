import asyncio
import logging
import os
from typing import Dict, Any

import requests

MODULE_NAME = "censys"
SUPPORTED_INPUT_TYPES = ["ip", "domain", "url"]
DESCRIPTION = "Censys host and domain intelligence"
VERSION = "1.0.0"
ENABLED = True

logger = logging.getLogger(__name__)


def _query_censys(target: str, api_id: str, api_secret: str) -> Dict[str, Any]:
    if not api_id or not api_secret:
        raise ValueError("Censys credentials not configured")

    if target.startswith("http"):
        target = target.split("//", 1)[-1].split("/", 1)[0]

    url = f"https://search.censys.io/api/v2/hosts/{target}"
    response = requests.get(url, auth=(api_id, api_secret), timeout=30)
    response.raise_for_status()
    return response.json()


async def run(target: str, config) -> Dict[str, Any]:
    api_id = config.api.censys_api_id or os.getenv("CENSYS_API_ID")
    api_secret = config.api.censys_api_secret or os.getenv("CENSYS_API_SECRET")

    if not api_id or not api_secret:
        return {
            "module": MODULE_NAME,
            "status": "disabled",
            "data": {"error": "CENSYS_API_ID or CENSYS_API_SECRET not configured"},
            "confidence": 0.0,
        }

    try:
        result = await asyncio.to_thread(_query_censys, target, api_id, api_secret)
        return {
            "module": MODULE_NAME,
            "status": "success",
            "data": result,
            "confidence": 0.75,
            "type": "censys_data",
        }
    except Exception as exc:
        logger.exception("Censys integration failed")
        return {
            "module": MODULE_NAME,
            "status": "failed",
            "data": {"error": str(exc)},
            "confidence": 0.1,
        }
