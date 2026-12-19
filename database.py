import sqlite3

def save_medicine(name, medicine, time, frequency):
    connection = sqlite3.connect("medicine.db")
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS medicines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            medicine TEXT,
            time TEXT,
            frequency TEXT
        )
    """)

    cursor.execute("""
        INSERT INTO medicines (name, medicine, time, frequency)
        VALUES (?, ?, ?, ?)
    """, (name, medicine, time, frequency))

    connection.commit()
    connection.close()


def show_medicines():
    connection = sqlite3.connect("medicine.db")
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM medicines")
    records = cursor.fetchall()

    print("\n--- SAVED MEDICINES ---")

    for record in records:
        print(record)

    connection.close()