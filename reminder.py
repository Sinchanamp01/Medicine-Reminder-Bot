
import sqlite3
import threading
import time
import os

from datetime import datetime
from plyer import notification


DB_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "medicine.db"
)


def check_reminders():

    notified = set()

    print("MediCare reminder service started!", flush=True)
    print("Database:", DB_PATH, flush=True)

    while True:

        try:

            now = datetime.now()
            current_time = now.strftime("%H:%M")
            today = now.date()

            print("\nChecking at:", current_time, flush=True)

            with sqlite3.connect(DB_PATH) as connection:

                connection.row_factory = sqlite3.Row

                records = connection.execute("""
                    SELECT id, time
                    FROM medicines
                    WHERE user_id IS NOT NULL
                """).fetchall()

            print("Total reminders:", len(records), flush=True)

            for record in records:

                saved_time = str(record["time"]).strip()

                reminder_key = (today, record["id"])

                print(
                    "Reminder ID:", record["id"],
                    "| Scheduled:", saved_time,
                    "| Current:", current_time,
                    flush=True
                )

                if (
                    saved_time == current_time
                    and reminder_key not in notified
                ):

                    print("TIME MATCH FOUND!", flush=True)

                    notification.notify(
                        title="MediCare Medicine Reminder",
                        message=(
                            "Your scheduled medicine reminder is due. "
                            "Open MediCare to check your saved details."
                        ),
                        timeout=10
                    )

                    notified.add(reminder_key)

                    print("Notification sent!", flush=True)

            notified = {
                item for item in notified
                if item[0] == today
            }

        except Exception as error:

            print("Reminder service error:", error, flush=True)

        time.sleep(5)


def start_reminder_service():

    reminder_thread = threading.Thread(
        target=check_reminders,
        daemon=True
    )

    reminder_thread.start()
