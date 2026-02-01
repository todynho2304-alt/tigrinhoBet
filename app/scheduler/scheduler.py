from __future__ import annotations

from datetime import datetime

from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session

from app.core.config import ConfigBundle
from app.scheduler.jobs import run_daily_jobs, run_live_refresh


def start_scheduler(session_factory, config: ConfigBundle) -> BackgroundScheduler:
    scheduler = BackgroundScheduler(timezone=config.global_config.timezone)

    def run_daily() -> None:
        with session_factory() as session:
            run_daily_jobs(session, config)

    def run_live() -> None:
        with session_factory() as session:
            run_live_refresh(session, config)

    scheduler.add_job(run_daily, "cron", hour=6, minute=0, id="daily_jobs")
    scheduler.add_job(
        run_live,
        "interval",
        seconds=config.global_config.realtime_refresh_seconds,
        id="live_refresh",
        next_run_time=datetime.utcnow(),
    )
    scheduler.start()
    return scheduler
