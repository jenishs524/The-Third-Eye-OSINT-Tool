import asyncio
import logging
from typing import Dict, Any

import shodan
from core.input_classifier import is_ip, is_domain, is_url

MODULE_NAME = "shodan"
SUPPORTED_INPUT_TYPES = ["ip", "domain", "url"]
DESCRIPTION = "Shodan host and search intelligence"
VERSION = "1.0.0"
ENABLED = True

logger = logging.getLogger(__name__)


def _query_shodan(target: str, api_key: str) -> Dict[str, Any]:
    client = shodan.Shodan(api_key)

    if is_ip(target):
        return client.host(target)

    if is_url(target):
        domain = target.split("//", 1)[-1].split("/", 1)[0]
        return client.search(domain)

    if is_domain(target):
        return client.search(target)

    return client.search(target)


async def run(target: str, config) -> Dict[str, Any]:
    api_key = config.api.shodan_api_key
    if not api_key:
        return {
            "module": MODULE_NAME,
            "status": "disabled",
            "data": {"error": "SHODAN_API_KEY not configured"},
            "confidence": 0.0,
        }

    try:
        result = await asyncio.to_thread(_query_shodan, target, api_key)
        return {
            "module": MODULE_NAME,
            "status": "success",
            "data": result,
            "confidence": 0.8,
            "type": "shodan_data",
        }
    except shodan.APIError as exc:
        logger.warning("Shodan API error: %s", exc)
        return {
            "module": MODULE_NAME,
            "status": "failed",
            "data": {"error": str(exc)},
            "confidence": 0.2,
        }
    except Exception as exc:
        logger.exception("Shodan integration failed")
        return {
            "module": MODULE_NAME,
            "status": "failed",
            "data": {"error": str(exc)},
            "confidence": 0.1,
        }
