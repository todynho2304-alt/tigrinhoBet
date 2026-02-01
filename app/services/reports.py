from __future__ import annotations

from datetime import datetime
from typing import List

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import models
from app.services.match_cards import build_match_card


def generate_daily_report(session: Session) -> str:
    fixtures = session.execute(select(models.Fixture).order_by(models.Fixture.kickoff_at)).scalars().all()
    cards = [build_match_card(session, fixture) for fixture in fixtures]
    rows = "".join(
        f"<tr><td>{card['league']}</td><td>{card['teams']['home']['name']}</td>"
        f"<td>{card['teams']['away']['name']}</td><td>{card['kickoff_at']}</td>"
        f"<td>{card.get('confidence', 0):.2f}</td></tr>"
        for card in cards
    )
    html = f"""
    <html><head><title>Daily Report</title></head><body>
    <h1>Relatório diário</h1>
    <p>Gerado em {datetime.utcnow().isoformat()}</p>
    <table border="1">
    <tr><th>Liga</th><th>Casa</th><th>Fora</th><th>Kickoff</th><th>Confiança</th></tr>
    {rows}
    </table>
    <p><em>Probabilidade não é garantia. Conteúdo apenas informativo.</em></p>
    </body></html>
    """
    return html

