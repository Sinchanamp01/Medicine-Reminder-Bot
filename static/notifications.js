document.addEventListener("DOMContentLoaded", () => {

    const enableButton = document.getElementById("enableNotifications");
    const reminders = document.querySelectorAll(".reminder-item");
    const notified = new Set();

    let audioContext;

    // Enable browser notifications and sound
    if (enableButton) {
        enableButton.addEventListener("click", async () => {

            try {
                const AudioClass = window.AudioContext ||
                    window.webkitAudioContext;

                if (AudioClass) {
                    audioContext = audioContext || new AudioClass();
                    await audioContext.resume();
                }

                if ("Notification" in window) {
                    const permission =
                        await Notification.requestPermission();

                    enableButton.textContent =
                        permission === "granted"
                            ? "Notifications enabled"
                            : "In-page reminders enabled";
                } else {
                    enableButton.textContent =
                        "In-page reminders enabled";
                }

            } catch (error) {
                console.error(error);
            }
        });
    }

    // Play notification sound
    function playSound() {

        if (!audioContext ||
            audioContext.state !== "running") return;

        const oscillator = audioContext.createOscillator();
        const gain = audioContext.createGain();

        oscillator.connect(gain);
        gain.connect(audioContext.destination);

        oscillator.type = "sine";
        oscillator.frequency.value = 800;
        gain.gain.value = 0.12;

        oscillator.start();
        oscillator.stop(audioContext.currentTime + 0.5);
    }

    // Display reminder popup
    function showReminder() {

        const popup = document.createElement("div");

        popup.className = "medicine-notification";
        popup.setAttribute("role", "alert");

        popup.innerHTML = `
            <div class="notification-content">
                <h3>🔔 MediCare AI Reminder</h3>
                <p>Your scheduled medicine reminder is due.</p>
                <p>Please check your saved medicine details.</p>
                <button type="button">Dismiss</button>
            </div>
        `;

        popup.querySelector("button").addEventListener(
            "click", () => popup.remove()
        );

        document.body.appendChild(popup);

        playSound();

        if ("Notification" in window &&
            Notification.permission === "granted") {

            try {
                new Notification("MediCare AI Reminder", {
                    body: "Your scheduled reminder is due. Open MediCare to check your details."
                });
            } catch (error) {
                console.error(error);
            }
        }
    }

    // Check saved reminder times
    function checkReminders() {

        const now = new Date();

        const hours = String(now.getHours()).padStart(2, "0");
        const minutes = String(now.getMinutes()).padStart(2, "0");

        const currentTime = `${hours}:${minutes}`;

        const today = now.toDateString();

        reminders.forEach((reminder, index) => {

            const timeElement =
                reminder.querySelector(".time-pill");

            if (!timeElement) return;

            const savedTime = timeElement.textContent.trim();

            const key = `${today}-${index}-${savedTime}`;

            if (savedTime === currentTime &&
                !notified.has(key)) {

                notified.add(key);
                showReminder();
            }
        });
    }

    checkReminders();

    setInterval(checkReminders, 5000);

});