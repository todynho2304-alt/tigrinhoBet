from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    timestamp: datetime


class MatchCard(BaseModel):
    fixture_id: int
    league: str
    kickoff_at: str
    teams: Dict[str, Dict[str, Any]]
    key_stats: Dict[str, Any]
    players: Dict[str, List[Dict[str, Any]]]
    probabilities: Dict[str, Any]
    confidence: float
    drivers: Dict[str, Any]
    disclaimer: str
    generated_at: str


class TodayResponse(BaseModel):
    date: str
    matches: List[MatchCard]

