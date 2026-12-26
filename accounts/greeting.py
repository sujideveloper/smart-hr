from django.utils import timezone

MESSAGES = {
    "Good morning": [
        "A fresh day. Start with one small win.",
        "Your effort today builds your tomorrow.",
        "Begin calmly and finish strongly.",
        "One step at a time is still progress.",
        "Bring your best energy to the team.",
        "Learn something new today.",
        "A good start makes the day lighter.",
    ],
    "Good afternoon": [
        "Halfway there. Keep going.",
        "Take a short break, then begin again.",
        "Small progress still counts.",
        "Stay focused on what matters most.",
        "Ask for help when you need it.",
        "Drink some water and carry on.",
        "You are doing better than you think.",
    ],
    "Good evening": [
        "Nice work today. Remember to check out.",
        "Finish one last thing and relax.",
        "Be proud of what you completed.",
        "Note tomorrow's first task before you leave.",
        "Every day teaches something.",
        "Thank someone who helped you today.",
        "You showed up, and that matters.",
    ],
    "Good night": [
        "Rest well. Tomorrow is a new chance.",
        "Put work aside and sleep peacefully.",
        "A rested mind learns faster.",
        "Let today's worries wait till morning.",
        "Good sleep gives a good start.",
        "Well done today. Time to recharge.",
        "Dream big and wake up fresh.",
    ],
}

def get_greeting():
    now = timezone.localtime()
    if 5 <= now.hour < 12:
        title = "Good morning"
    elif 12 <= now.hour < 17:
        title = "Good afternoon"
    elif 17 <= now.hour < 21:
        title = "Good evening"
    else:
        title = "Good night"
    day = now.date().toordinal() % 7
    return title, MESSAGES[title][day]