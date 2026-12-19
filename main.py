
import threading

from database import save_medicine, show_medicines
from chatbot import run_chatbot
from reminder import start_reminder


def add_medicine():

    print("\n--- ADD MEDICINE ---")

    name = input("Enter your name: ")
    medicine = input("Enter medicine name: ")
    time = input("Enter reminder time (HH:MM AM/PM): ")
    frequency = input("Enter prescribed frequency: ")

    save_medicine(name, medicine, time, frequency)

    print("\nMedicine details saved successfully!")


def main():

    reminder_started = False

    print("\n================================")
    print("   AI MEDICINE REMINDER BOT")
    print("================================")

    while True:

        print("\n1. Add Medicine")
        print("2. Show Saved Medicines")
        print("3. Start Medicine Reminders")
        print("4. Chat with Chatbot")
        print("5. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            add_medicine()

        elif choice == "2":
            show_medicines()

        elif choice == "3":

            if not reminder_started:

                reminder_thread = threading.Thread(
                    target=start_reminder,
                    daemon=True
                )

                reminder_thread.start()
                reminder_started = True

                print("Reminder system started successfully!")

            else:
                print("Reminder system is already running.")

        elif choice == "4":
            run_chatbot()

        elif choice == "5":
            print("\nThank you for using MediCare Assistant!")
            break

        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
