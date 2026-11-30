import re
from datetime import datetime, timedelta

class TaskParser:

    def parse(self, command):
        command = command.lower()

        # ⚡ EVENT
        if command.startswith("when"):
            return self.parse_event(command)

        # 🔀 CONDITIONAL
        if "if" in command and "then" in command:
            return self.parse_conditional(command)

        time_data = self.extract_time(command)
        if not time_data:
            return None

        actions = self.extract_actions_with_order(command)

        return {
            **time_data,
            "actions": actions
        }

    # ================= EVENT =================

    def parse_event(self, command):
        parts = command.replace("when", "").split(" ", 1)

        if len(parts) < 2:
            return None

        trigger_part = parts[0]
        action_part = parts[1]

        return {
            "type": "event",
            "trigger": self.extract_event(trigger_part),
            "actions": self.extract_actions_with_order(action_part)
        }

    def extract_event(self, text):

        if "wifi" in text:
            return {"event": "wifi_connected"}

        if "startup" in text or "system" in text:
            return {"event": "system_start"}

        if "battery" in text:
            return {"event": "battery_low"}

        return {"event": "unknown", "raw": text}

    # ================= CONDITIONAL =================

    def parse_conditional(self, command):
        condition_part = command.split("then")[0].replace("if", "").strip()
        action_part = command.split("then")[1].strip()

        return {
            "type": "conditional",
            "condition": self.extract_condition(condition_part),
            "actions": self.extract_actions_with_order(action_part)
        }

    def extract_condition(self, text):
        match = re.search(r'(\w+)\s*(<|>|==|<=|>=)\s*(\d+)', text)

        if not match:
            return {"raw": text}

        return {
            "left": match.group(1),
            "operator": match.group(2),
            "right": int(match.group(3))
        }

    # ================= TIME =================

    def extract_time(self, command):

        if "in" in command:
            if "minute" in command:
                minutes = int(re.search(r'\d+', command).group())
                return {"type": "delay", "minutes": minutes}

            if "hour" in command:
                hours = int(re.search(r'\d+', command).group())
                return {"type": "delay", "minutes": hours * 60}

        if "tomorrow" in command:
            time = self.extract_hour_or_period(command)
            return {
                "type": "one_time",
                "datetime": str(self.future_day(1, time))
            }

        if "tonight" in command:
            return {
                "type": "one_time",
                "datetime": str(self.today_at(21))
            }

        if "every day" in command or "daily" in command:
            return {"type": "daily", "time": self.extract_hour_or_period(command)}

        if "every weekday" in command:
            return {"type": "weekly", "days": [0,1,2,3,4], "time": self.extract_hour_or_period(command)}

        if "every weekend" in command:
            return {"type": "weekly", "days": [5,6], "time": self.extract_hour_or_period(command)}

        days = {"monday":0,"tuesday":1,"wednesday":2,"thursday":3,"friday":4,"saturday":5,"sunday":6}

        for d in days:
            if f"every {d}" in command:
                return {"type": "weekly", "days": [days[d]], "time": self.extract_hour_or_period(command)}

        return None

    def extract_hour_or_period(self, command):

        match = re.search(r'(\d{1,2})(am|pm)', command)
        if match:
            hour = int(match.group(1))
            period = match.group(2)

            if period == "pm" and hour != 12:
                hour += 12
            if period == "am" and hour == 12:
                hour = 0

            return f"{hour:02d}:00"

        if "morning" in command: return "08:00"
        if "afternoon" in command: return "14:00"
        if "evening" in command: return "18:00"
        if "night" in command: return "21:00"

        return "09:00"

    def today_at(self, hour):
        now = datetime.now()
        return now.replace(hour=hour, minute=0, second=0, microsecond=0)

    def future_day(self, days, time_str):
        hour = int(time_str.split(":")[0])
        return (datetime.now() + timedelta(days=days)).replace(hour=hour, minute=0, second=0, microsecond=0)

    # ================= ACTIONS =================

    def extract_actions_with_order(self, command):

        if "first" in command or "then" in command:
            parts = re.split(r'first|then', command)
        else:
            parts = re.split(r'\band\b|,', command)

        actions = []
        priority = 1

        for part in parts:
            part = part.strip()
            if not part:
                continue

            action = self.identify_action(part)
            action["priority"] = priority
            actions.append(action)
            priority += 1

        return actions

    def identify_action(self, text):

        if "music" in text:
            return {"intent": "play_music"}

        if "news" in text:
            return {"intent": "get_news"}

        if "weather" in text:
            return {"intent": "get_weather"}

        if "remind" in text:
            return {"intent": "reminder", "data": {"text": text}}

        return {"intent": "unknown", "text": text}