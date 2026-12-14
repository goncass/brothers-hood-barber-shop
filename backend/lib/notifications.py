import logging
import os

import requests

logger = logging.getLogger(__name__)


def send_booking_email(*, to: str, name: str, date: str, time: str, barber: str, service: str) -> None:
    api_key = os.environ.get("RESEND_API_KEY", "")
    sender = os.environ.get("EMAIL_FROM", "")
    if not api_key or not sender:
        logger.warning("Email notification skipped: RESEND_API_KEY or EMAIL_FROM is missing")
        return

    payload = {
        "from": sender,
        "to": [to],
        "subject": "Confirmação da tua marcação — Brother's Hood Barber Shop",
        "text": (
            f"Olá {name},\n\n"
            "A tua marcação ficou confirmada na Brother's Hood Barber Shop.\n\n"
            f"Serviço: {service}\n"
            f"Data: {date}\n"
            f"Hora: {time}\n"
            f"Barbeiro: {barber}\n\n"
            "Obrigado pela preferência!"
        ),
    }
    response = requests.post(
        "https://api.resend.com/emails",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json=payload,
        timeout=15,
    )
    response.raise_for_status()


def send_reminder_email(*, to: str, name: str, date: str, time: str, barber: str, service: str) -> None:
    api_key = os.environ.get("RESEND_API_KEY", "")
    sender = os.environ.get("EMAIL_FROM", "")
    if not api_key or not sender:
        logger.warning("Reminder email skipped: RESEND_API_KEY or EMAIL_FROM is missing")
        return

    payload = {
        "from": sender,
        "to": [to],
        "subject": "Lembrete: tens uma marcação amanhã — Brother's Hood Barber Shop",
        "text": (
            f"Olá {name},\n\n"
            "Lembrete: falta aproximadamente 24 horas para a tua marcação.\n\n"
            f"Serviço: {service}\n"
            f"Data: {date}\n"
            f"Hora: {time}\n"
            f"Barbeiro: {barber}\n\n"
            "Até amanhã!"
        ),
    }
    response = requests.post(
        "https://api.resend.com/emails",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json=payload,
        timeout=15,
    )
    response.raise_for_status()

