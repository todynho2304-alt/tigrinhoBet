from __future__ import annotations

from datetime import datetime
from typing import List

from sqlalchemy.orm import Session

from app.providers.interfaces import LiveEventsProvider
from app.services.ingestion import upsert_fixtures


def refresh_live_fixtures(session: Session, provider: LiveEventsProvider, league_ids: List[str]) -> int:
    fixtures = provider.get_live_fixtures(league_ids)
    upsert_fixtures(session, fixtures)
    return len(fixtures)
