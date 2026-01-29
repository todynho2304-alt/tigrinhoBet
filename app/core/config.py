from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List

import yaml
from pydantic import BaseModel
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "tigrinhoBet"
    environment: str = "development"
    database_url: str = "postgresql+psycopg://postgres:postgres@db:5432/tigrinho"
    timezone: str = "America/Sao_Paulo"
    admin_token: str = "changeme"
    provider_mode: str = "mock"
    provider_base_url: str = "https://api.example.com"
    provider_api_key: str = "changeme"
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


class LeagueConfig(BaseModel):
    league_name: str
    country: str
    season_mode: str
    provider_league_id: str
    enabled: bool = True


class GlobalConfig(BaseModel):
    timezone: str
    update_intervals: Dict[str, int]
    markets_enabled: List[str]
    ou_lines: List[float]
    confidence_min_default: float
    max_goals_poisson: int
    rolling_windows: List[int]
    realtime_refresh_seconds: int


@dataclass
class ConfigBundle:
    settings: Settings
    leagues: List[LeagueConfig]
    global_config: GlobalConfig


CONFIG_DIR = Path(__file__).resolve().parents[2] / "config"


def load_yaml(path: Path) -> Dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Missing config file: {path}")
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def load_configs() -> ConfigBundle:
    settings = Settings()
    leagues_raw = load_yaml(CONFIG_DIR / "leagues.yaml")
    global_raw = load_yaml(CONFIG_DIR / "global.yaml")
    leagues = [LeagueConfig(**item) for item in leagues_raw.get("leagues", [])]
    global_config = GlobalConfig(**global_raw)
    return ConfigBundle(settings=settings, leagues=leagues, global_config=global_config)
