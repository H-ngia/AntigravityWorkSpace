"""STEP 3 (Tier 1 & Tier 3) — DOI Resolution & Publisher Landing Checker.
Validates DOI syntax against ISO 26324 and resolves DOIs via the authoritative
Handle API (https://doi.org/api/handles/{doi}) plus optional publisher URL check.
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, Optional


VALID_DOI_SYNTAX = re.compile(r"^10\.\d{4,9}/[-._;()/:A-Za-z0-9]+$")


def normalize_doi(raw_doi: str) -> str:
    """Normalize a raw DOI string by stripping URL prefixes and trailing punctuation."""
    s = raw_doi.strip()
    s = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", s, flags=re.IGNORECASE)
    s = re.sub(r"^doi:\s*", "", s, flags=re.IGNORECASE)
    return s.rstrip(".,;)]}")


def is_valid_doi_syntax(doi: str) -> bool:
    """Check whether a normalized DOI matches ISO 26324 syntax."""
    if not doi:
        return False
    return bool(VALID_DOI_SYNTAX.match(normalize_doi(doi)))


def resolve_doi_handle(doi: str, timeout: int = 8) -> Dict[str, Any]:
    """Tier 1: Resolve DOI via doi.org Handle REST API.
    Returns dictionary with syntax_valid, resolves, target_url, response_code, error.
    """
    clean = normalize_doi(doi)
    if not is_valid_doi_syntax(clean):
        return {
            "doi": clean,
            "syntax_valid": False,
            "resolves": False,
            "target_url": None,
            "response_code": None,
            "error": "INVALID_DOI_SYNTAX",
        }

    url = f"https://doi.org/api/handles/{urllib.parse.quote(clean)}"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "PROPCON-HalluCheck/1.0 (mailto:propcon-audit@local)",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            resp_code = payload.get("responseCode")
            target_url: Optional[str] = None
            for val in payload.get("values", []):
                if val.get("type") == "URL":
                    data_obj = val.get("data", {})
                    if isinstance(data_obj, dict):
                        target_url = data_obj.get("value")
                    break
            return {
                "doi": clean,
                "syntax_valid": True,
                "resolves": resp_code == 1,
                "target_url": target_url,
                "response_code": resp_code,
                "error": None if resp_code == 1 else f"HANDLE_RESPONSE_{resp_code}",
            }
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return {
                "doi": clean,
                "syntax_valid": True,
                "resolves": False,
                "target_url": None,
                "response_code": 100,
                "error": "DOI_NOT_FOUND_404",
            }
        return {
            "doi": clean,
            "syntax_valid": True,
            "resolves": None,
            "target_url": None,
            "response_code": e.code,
            "error": f"HTTP_ERROR_{e.code}",
        }
    except Exception as exc:
        return {
            "doi": clean,
            "syntax_valid": True,
            "resolves": None,
            "target_url": None,
            "response_code": None,
            "error": f"NETWORK_ERROR: {exc}",
        }


def check_publisher_url(url: str, timeout: int = 8) -> Dict[str, Any]:
    """Tier 3: Perform a lightweight HEAD/GET check on the publisher target URL."""
    if not url or not url.startswith("http"):
        return {"url": url, "reachable": None, "status_code": None, "final_url": None}

    req = urllib.request.Request(
        url,
        method="HEAD",
        headers={"User-Agent": "Mozilla/5.0 (compatible; PROPCON-HalluCheck/1.0)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return {
                "url": url,
                "reachable": resp.status < 400,
                "status_code": resp.status,
                "final_url": resp.geturl(),
            }
    except urllib.error.HTTPError as e:
        # Many academic publishers block HEAD (403/405) to bots while valid
        return {
            "url": url,
            "reachable": True if e.code in (403, 405, 429) else False,
            "status_code": e.code,
            "final_url": url,
        }
    except Exception as exc:
        return {"url": url, "reachable": None, "status_code": None, "error": str(exc)}
