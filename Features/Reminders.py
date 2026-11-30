import json
from datetime import datetime, timedelta
import dateparser
import re

TASKS_FILE = "Data/Tasks.json"


# -------------------------
# FILE HANDLING
# -------------------------

def load_tasks():
    try:
        with open(TASKS_FILE, "r") as f:
            data = json.load(f)
            if "reminders" not in data:
                data["reminders"] = []
            return data
    except:
        return {"reminders": []}


def save_tasks(data):
    with open(TASKS_FILE, "w") as f:
        json.dump(data, f, indent=4)


# -------------------------
# TIME ENGINE
# -------------------------

def extract_time(text):
    text = text.lower()
    now = datetime.now()

    patterns = [
        (r"in (\d+)\s*(second|seconds|sec|secs)", "seconds"),
        (r"in (\d+)\s*(minute|minutes|min|mins)", "minutes"),
        (r"in (\d+)\s*(hour|hours|hr|hrs)", "hours"),
        (r"in (\d+)\s*(day|days)", "days"),
    ]

    for pattern, unit in patterns:
        match = re.search(pattern, text)
        if match:
            value = int(match.group(1))
            return now + timedelta(**{unit: value})

    return dateparser.parse(
        text,
        settings={
            "PREFER_DATES_FROM": "future",
            "RELATIVE_BASE": now
        }
    )


# -------------------------
# TASK EXTRACTION
# -------------------------

def extract_task(text):
    text = text.lower()

    text = re.sub(r"remind me to|remind me", "", text)

    text = re.sub(
        r"(in \d+ .*|at .*|on .*|tomorrow|next .*|after .*|by .*)",
        "",
        text
    )

    text = text.strip()

    return text.capitalize() if text else "Reminder"


# -------------------------
# MAIN FUNCTION
# -------------------------

def set_reminder(user_input):
    data = load_tasks()

    dt = extract_time(user_input)

    if not dt:
        print("❌ Could not understand time.")
        return

    task = extract_task(user_input)

    reminder = {
        "type": "reminder",
        "text": task,
        "time": dt.strftime("%Y-%m-%d %H:%M:%S"),
        "done": False
    }

    data["reminders"].append(reminder)
    save_tasks(data)

    print(f"✅ Reminder set: {task} at {reminder['time']}")