
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline


# TRAINING DATA
training_data = {

    "greeting": [
        "hello", "hi", "hey", "hey there",
        "good morning", "good afternoon",
        "good evening", "how are you",
        "what's up", "nice to meet you"
    ],

    "add_medicine": [
        "how to add medicine",
        "how can I save medicine",
        "add a new tablet",
        "I want to add a reminder",
        "save medicine details",
        "how to enter medicine",
        "I need to save a new medicine",
        "help me add medicine",
        "create a medicine reminder",
        "add medicine reminder",
        "save a new reminder",
        "how do I add a tablet"
    ],

    "view_medicine": [
        "show my medicines",
        "show medicine",
        "view medicine",
        "view medicines",
        "view medicine reminders",
        "show my medicine reminders",
        "where are my medicines",
        "view saved medicines",
        "display my reminders",
        "list all medicines",
        "list my medicines",
        "what medicines have I saved",
        "show my saved medicines",
        "see my medicines",
        "check my reminders",
        "what reminders have I saved",
        "display my medicines",
        "show medicine list",
        "open my medicine history",
        "I want to see my medicines",
        "view medicine list"
    ],

    "delete_medicine": [
        "delete medicine",
        "remove a reminder",
        "how to delete medicine",
        "I want to remove a medicine",
        "cancel a saved reminder",
        "delete my medicine",
        "remove medicine reminder",
        "how can I delete a reminder"
    ],

    "application_help": [
        "what is medicare",
        "explain this application",
        "how to use this application",
        "what does this chatbot do",
        "tell me about medicare assistant",
        "how does this website work"
    ],

    "reminder_help": [
        "how do reminders work",
        "how to set reminder time",
        "when will I get notification",
        "how to schedule a reminder",
        "will this application notify me"
    ],

    "thanks": [
        "thank you",
        "thanks",
        "that was helpful",
        "thank you so much"
    ],

    "goodbye": [
        "bye",
        "goodbye",
        "see you later",
        "exit chatbot"
    ],

    "medical_advice": [
        "which medicine should I take",
        "what dose should I take",
        "can I change my dosage",
        "should I stop my medicine",
        "which tablet is best for me"
    ]
}


# CHATBOT RESPONSES
responses = {

    "greeting":
        "Hello! Welcome to MediCare Assistant. How can I help you?",

    "add_medicine":
        "Open Add Medicine Reminder, enter your medicine name, reminder time and prescribed frequency. Then click Save Reminder.",

    "view_medicine":
        "You can see all your saved medicines in the My Medicine Reminders section. You can also open Medicine History to see your saved records.",

    "delete_medicine":
        "Find the medicine in My Medicine Reminders and click the Delete button.",

    "application_help":
        "MediCare is a medicine reminder application. It helps users save and manage their medicine schedules.",

    "reminder_help":
        "Enter a reminder time while adding a medicine. Keep the application running for desktop notifications.",

    "thanks":
        "You're welcome! Thank you for using MediCare Assistant.",

    "goodbye":
        "Goodbye! Have a nice day.",

    "medical_advice":
        "I can help with application features, but I cannot recommend medicines or dosages. Please follow your healthcare professional's instructions."
}
# EXTENDED CHATBOT TRAINING DATA

training_data.update({

    "profile_help": [
        "where is my profile",
        "show my profile",
        "open my account",
        "view my account details",
        "how to access my profile"
    ],

    "edit_profile": [
        "edit my profile",
        "change my name",
        "update my email",
        "modify account details",
        "how to edit my profile"
    ],

    "history_help": [
        "where is medicine history",
        "open history page",
        "show reminder history",
        "view my history",
        "find saved reminder history"
    ],

    "notification_help": [
        "notification not working",
        "reminder notification missing",
        "why am I not getting notifications",
        "desktop notification problem",
        "notification failed"
    ]

})


responses.update({

    "profile_help":
        "Click My Profile on your dashboard to view your account details.",

    "edit_profile":
        "Open My Profile, update your details and click Save Changes.",

    "history_help":
        "Click Medicine History on your dashboard to view your saved reminders.",

    "notification_help":
        "Check whether the reminder service is running and desktop notifications are enabled. Notifications are not guaranteed, so do not rely on this application alone."

})


# PREPARE TRAINING DATA
X = []
y = []

for intent, examples in training_data.items():
    for example in examples:
        X.append(example)
        y.append(intent)


# MACHINE LEARNING MODEL
model = Pipeline([
    ("tfidf", TfidfVectorizer(
        ngram_range=(1, 2),
        strip_accents="unicode"
    )),
    ("classifier", LogisticRegression(max_iter=1000))
])


# TRAIN MODEL
model.fit(X, y)



def chatbot_response(message):

    message = message.lower().strip()

    if not message:
        return "Please enter a message."

    # Medical safety check
    if any(word in message for word in [
        "dosage", "dose", "which medicine should",
        "stop my medicine", "change my dosage"
    ]):
        return responses["medical_advice"]
        # New application features

    if any(phrase in message for phrase in [
        "edit my profile", "edit profile",
        "change my name", "update my email"
    ]):
        return responses["edit_profile"]

    if "profile" in message:
        return responses["profile_help"]

    if "history" in message:
        return responses["history_help"]

    if any(phrase in message for phrase in [
        "notification not working",
        "notification problem",
        "not getting notifications",
        "notification failed"
    ]):
        return responses["notification_help"]

    # View medicine reminders
    if any(phrase in message for phrase in [
        "view medicine",
        "view medicines",
        "view reminder",
        "show medicine",
        "show my medicines",
        "list my reminders",
        "list medicines",
        "list my medicines",
        "my saved medicines",
        "display my medicines",
        "see my medicines",
        "check my reminders"
    ]):
        return responses["view_medicine"]

    # Add medicine reminders
    if any(word in message for word in [
        "add medicine", "add reminder",
        "save medicine", "create reminder"
    ]):
        return responses["add_medicine"]

    # Delete medicine reminders
    if any(word in message for word in [
        "delete medicine", "delete reminder",
        "remove medicine", "remove reminder"
    ]):
        return responses["delete_medicine"]

    # Machine learning prediction
    predicted_intent = model.predict([message])[0]

    probabilities = model.predict_proba([message])[0]
    confidence = max(probabilities)

    if confidence < 0.30:
        return (
            "I'm not sure I understood. You can ask me "
            "about adding, viewing or deleting medicine reminders."
        )

    return responses[predicted_intent]
