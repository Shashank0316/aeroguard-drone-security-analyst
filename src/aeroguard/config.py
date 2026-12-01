"""Configuration loaded from environment variables (with safe demo defaults)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


def _truthy(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    database_path: Path = Path(os.getenv("AEROGUARD_DATABASE", "data/aeroguard.db"))
    after_hours_start: int = int(os.getenv("AEROGUARD_AFTER_HOURS_START", "22"))
    after_hours_end: int = int(os.getenv("AEROGUARD_AFTER_HOURS_END", "5"))
    loitering_threshold_minutes: int = int(os.getenv("AEROGUARD_LOITERING_MINUTES", "10"))
    repeated_vehicle_window_hours: int = int(os.getenv("AEROGUARD_REPEAT_WINDOW_HOURS", "24"))
    repeated_vehicle_threshold: int = int(os.getenv("AEROGUARD_REPEAT_COUNT", "2"))
    max_demo_altitude_m: float = float(os.getenv("AEROGUARD_MAX_ALTITUDE_M", "120"))
    restricted_zones: tuple[str, ...] = tuple(
        value.strip().lower()
        for value in os.getenv(
            "AEROGUARD_RESTRICTED_ZONES", "main gate,warehouse,loading bay,perimeter"
        ).split(",")
        if value.strip()
    )
    vlm_enabled: bool = _truthy(os.getenv("AEROGUARD_VLM_ENABLED"), False)
    langchain_enabled: bool = _truthy(os.getenv("AEROGUARD_LANGCHAIN_ENABLED"), False)
    vlm_model: str = os.getenv("VLM_MODEL", "qwen2.5vl:3b")
    agent_model: str = os.getenv("AGENT_MODEL", "qwen2.5:3b")
    openai_base_url: str | None = os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1")
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "ollama")


settings = Settings()
