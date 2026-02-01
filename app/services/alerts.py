from __future__ import annotations

import hashlib
from datetime import datetime
from typing import List

import httpx
from sqlalchemy.orm import Session

from app.db import models


def build_alert_message(cards: List[dict]) -> str:
    lines = ["Resumo diário - top jogos por confiança"]
    for card in cards[:10]:
        lines.append(
            f"{card['league']}: {card['teams']['home']['name']} x {card['teams']['away']['name']}"
            f" (confiança {card.get('confidence', 0):.2f})"
        )
    lines.append("Probabilidade não é garantia; conteúdo informativo.")
    return "\n".join(lines)


def send_telegram_alert(session: Session, token: str, chat_id: str, cards: List[dict]) -> None:
    message = build_alert_message(cards)
    message_hash = hashlib.sha256(message.encode("utf-8")).hexdigest()
    for card in cards[:10]:
        session.add(
            models.AlertSent(
                fixture_id=card["fixture_id"],
                created_at=datetime.utcnow(),
                channel="telegram",
                message_hash=message_hash,
                payload_json=card,
            )
        )
    session.commit()

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    with httpx.Client(timeout=10) as client:
        client.post(url, json={"chat_id": chat_id, "text": message})

