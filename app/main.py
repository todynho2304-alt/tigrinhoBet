from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException, Response
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import load_configs
from app.core.logging import configure_logging
from app.db.base import Base
from app.db.session import get_engine, get_session_factory
from app.db import models
from app.schemas.api import HealthResponse, MatchCard, TodayResponse
from app.scheduler.jobs import run_daily_jobs
from app.scheduler.scheduler import start_scheduler
from app.services.match_cards import build_match_card
from app.services.reports import generate_daily_report

configure_logging()

config_bundle = load_configs()
settings = config_bundle.settings
engine = get_engine(settings)
SessionLocal = get_session_factory(settings)

scheduler = None
app = FastAPI(title="tigrinhoBet", version="1.0.0")

ALLOWED_FILE_DIRS = {
    "config": Path(__file__).resolve().parents[1] / "config",
    "docs": Path(__file__).resolve().parents[1] / "docs",
    "examples": Path(__file__).resolve().parents[1] / "examples",
}


@app.on_event("startup")
def startup() -> None:
    Base.metadata.create_all(bind=engine)
    global scheduler
    scheduler = start_scheduler(SessionLocal, config_bundle)


@app.on_event("shutdown")
def shutdown() -> None:
    if scheduler:
        scheduler.shutdown()


def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", timestamp=datetime.utcnow())


@app.get("/today", response_model=TodayResponse)
def today(league: str | None = None, db: Session = Depends(get_db)) -> TodayResponse:
    query = select(models.Fixture).order_by(models.Fixture.kickoff_at)
    if league:
        query = query.join(models.League).where(models.League.name.ilike(f"%{league}%"))
    fixtures = db.execute(query).scalars().all()
    matches = [MatchCard(**build_match_card(db, fixture)) for fixture in fixtures]
    return TodayResponse(date=str(date.today()), matches=matches)


@app.get("/match/{fixture_id}", response_model=MatchCard)
def match_detail(fixture_id: int, db: Session = Depends(get_db)) -> MatchCard:
    fixture = db.execute(select(models.Fixture).where(models.Fixture.id == fixture_id)).scalar_one_or_none()
    if not fixture:
        raise HTTPException(status_code=404, detail="Fixture not found")
    return MatchCard(**build_match_card(db, fixture))


@app.get("/report/today")
def report_today(db: Session = Depends(get_db)) -> Response:
    html = generate_daily_report(db)
    return Response(content=html, media_type="text/html")


@app.get("/metrics")
def metrics(db: Session = Depends(get_db)) -> dict:
    record = db.execute(select(models.MetricsHistory).order_by(models.MetricsHistory.computed_at.desc())).scalars().first()
    return record.metrics_json if record else {"status": "no metrics"}


@app.get("/files")
def list_files() -> dict:
    catalog = {}
    for key, base in ALLOWED_FILE_DIRS.items():
        if base.exists():
            catalog[key] = sorted(path.name for path in base.iterdir() if path.is_file())
    return {"files": catalog}


@app.get("/files/{category}/{filename}")
def get_file(category: str, filename: str) -> Response:
    base = ALLOWED_FILE_DIRS.get(category)
    if not base:
        raise HTTPException(status_code=404, detail="Category not found")
    target = (base / filename).resolve()
    if base not in target.parents or not target.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(target)


@app.post("/admin/run-job")
def run_job(
    token: str | None = Header(default=None, alias="X-Admin-Token"),
    db: Session = Depends(get_db),
) -> dict:
    if token != settings.admin_token:
        raise HTTPException(status_code=401, detail="Unauthorized")
    run_daily_jobs(db, config_bundle)
    return {"status": "ok"}
