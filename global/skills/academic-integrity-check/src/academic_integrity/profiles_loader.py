"""Domain profile loader (defaults to GLOBAL)."""
import os
from typing import Any, Dict, Optional
import yaml

PROFILES_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "profiles",
)


def load_domain_profile(domain: Optional[str] = None) -> Dict[str, Any]:
    """Load a domain profile YAML; defaults to global.yaml."""
    key = (domain or "global").strip().lower()
    candidate = os.path.join(PROFILES_DIR, f"{key}.yaml")
    if not os.path.exists(candidate):
        candidate = os.path.join(PROFILES_DIR, "global.yaml")
    with open(candidate, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}
