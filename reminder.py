
import sqlite3
import threading
import time
import os

from contextlib import closing
from datetime import datetime
from plyer import notification


DB_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "medicine.db"
)


def check_reminders():

    print("MediCare reminder service started!", flush=True)

    while True:

        try:

            now = datetime.now()
            current_time = now.strftime("%H:%M")
            today = now.date().isoformat()

            with closing(sqlite3.connect(DB_PATH)) as connection:

                connection.row_factory = sqlite3.Row

                connection.execute("""
                    CREATE TABLE IF NOT EXISTS notification_log (
                        reminder_id INTEGER NOT NULL,
                        reminder_date TEXT NOT NULL,
                        reminder_time TEXT NOT NULL,
                        PRIMARY KEY (
                            reminder_id,
                            reminder_date,
                            reminder_time
                        )
                    )
                """)

                connection.commit()

                records = connection.execute("""
                    SELECT id, time
                    FROM medicines
                    WHERE user_id IS NOT NULL
                """).fetchall()

                for record in records:

                    saved_time = str(record["time"]).strip()

                    if saved_time != current_time:
                        continue

                    existing = connection.execute("""
                        SELECT 1 FROM notification_log
                        WHERE reminder_id = ?
                        AND reminder_date = ?
                        AND reminder_time = ?
                    """, (
                        record["id"],
                        today,
                        saved_time
                    )).fetchone()

                    if existing:
                        continue

                    notification.notify(
                        title="MediCare Medicine Reminder",
                        message=(
                            "Your scheduled medicine reminder is due. "
                            "Open MediCare to check your saved details."
                        ),
                        timeout=10
                    )

                    connection.execute("""
                        INSERT OR IGNORE INTO notification_log
                        VALUES (?, ?, ?)
                    """, (
                        record["id"],
                        today,
                        saved_time
                    ))

                    connection.commit()

                    print(
                        "Notification sent and recorded!",
                        flush=True
                    )

        except Exception as error:

            print("Reminder service error:", error, flush=True)

        time.sleep(5)


def start_reminder_service():

    reminder_thread = threading.Thread(
        target=check_reminders,
        daemon=True
    )

    reminder_thread.start()
