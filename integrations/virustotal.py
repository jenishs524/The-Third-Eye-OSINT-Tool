import asyncio
import logging
from typing import Dict, Any
from urllib.parse import quote

from virustotal_python import Virustotal
from core.input_classifier import is_hash, is_domain, is_url, is_ip

MODULE_NAME = "virustotal"
SUPPORTED_INPUT_TYPES = ["hash", "domain", "url", "ip"]
DESCRIPTION = "VirusTotal file and domain reputation intelligence"
VERSION = "1.0.0"
ENABLED = True

logger = logging.getLogger(__name__)


def _query_virustotal(target: str, api_key: str) -> Dict[str, Any]:
    vt = Virustotal(API_KEY=api_key)

    if is_hash(target):
        response = vt.request(f"files/{target}")
    elif is_ip(target):
        response = vt.request(f"ip_addresses/{target}")
    elif is_url(target):
        encoded = quote(target, safe="")
        response = vt.request(f"urls/{encoded}")
    elif is_domain(target):
        response = vt.request(f"domains/{target}")
    else:
        response = vt.request(f"domains/{target}")

    if hasattr(response, "json"):
        return response.json()
    return response


async def run(target: str, config) -> Dict[str, Any]:
    api_key = config.api.virustotal_api_key
    if not api_key:
        return {
            "module": MODULE_NAME,
            "status": "disabled",
            "data": {"error": "VIRUSTOTAL_API_KEY not configured"},
            "confidence": 0.0,
        }

    try:
        result = await asyncio.to_thread(_query_virustotal, target, api_key)
        return {
            "module": MODULE_NAME,
            "status": "success",
            "data": result,
            "confidence": 0.85,
            "type": "virustotal_data",
        }
    except Exception as exc:
        logger.exception("VirusTotal integration failed")
        return {
            "module": MODULE_NAME,
            "status": "failed",
            "data": {"error": str(exc)},
            "confidence": 0.1,
        }
