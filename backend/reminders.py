import asyncio
import logging
import os
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / ".env")

from lib.db import client, db  # noqa: E402
from lib.notifications import send_reminder_email  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)
LISBON = ZoneInfo("Europe/Lisbon")


async def run() -> None:
    now = datetime.now(LISBON)
    start = now + timedelta(hours=23, minutes=50)
    end = now + timedelta(hours=24, minutes=10)
    candidates = await db.appointments.find(
        {"status": "confirmed", "reminder_sent_at": {"$exists": False}},
        {"_id": 0},
    ).to_list(2000)

    sent = 0
    for appointment in candidates:
        appointment_at = datetime.fromisoformat(
            f"{appointment['date']}T{appointment['time']}"
        ).replace(tzinfo=LISBON)
        if not (start <= appointment_at <= end):
            continue
        try:
            await asyncio.to_thread(
                send_reminder_email,
                to=appointment["email"],
                name=appointment["name"],
                date=appointment["date"],
                time=appointment["time"],
                barber=appointment["barber_name"],
                service=appointment["service_name"],
            )
            await db.appointments.update_one(
                {"id": appointment["id"], "reminder_sent_at": {"$exists": False}},
                {"$set": {"reminder_sent_at": datetime.now(LISBON).isoformat()}},
            )
            sent += 1
        except Exception:
            logger.exception("Reminder email failed for appointment %s", appointment.get("id"))

    logger.info("Reminder run finished: %s email(s) sent", sent)
    client.close()


if __name__ == "__main__":
    asyncio.run(run())
