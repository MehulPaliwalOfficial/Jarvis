import time


class SecuritySystem:
    def __init__(self):
        self.logs = []
        self.user_profile = {
            "commands": [],
            "active_hours": [],
        }
        self.risk_level = "LOW"

    # -------------------------
    # 🧠 BEHAVIOR LEARNING
    # -------------------------
    def learn_behavior(self, command):
        self.user_profile["commands"].append(command)

        current_hour = time.localtime().tm_hour
        self.user_profile["active_hours"].append(current_hour)

    # -------------------------
    # 🧠 BEHAVIOR ANALYSIS
    # -------------------------
    def analyze_behavior(self, command, confidence=1.0):
        suspicious_keywords = ["delete", "shutdown", "format", "transfer"]

        risk = "LOW"

        # Keyword risk
        if any(word in command.lower() for word in suspicious_keywords):
            risk = "HIGH"

        # Confidence risk
        elif confidence < 0.5:
            risk = "MEDIUM"

        # Behavior anomaly
        if command not in self.user_profile["commands"]:
            risk = "MEDIUM"

        current_hour = time.localtime().tm_hour
        if self.user_profile["active_hours"]:
            avg_hour = sum(self.user_profile["active_hours"]) / len(self.user_profile["active_hours"])
            if abs(current_hour - avg_hour) > 6:
                risk = "MEDIUM"

        self.risk_level = risk
        return risk

    # -------------------------
    # ⚡ DECISION ENGINE
    # -------------------------
    def decide_action(self, risk):
        if risk == "LOW":
            return "ALLOW"

        elif risk == "MEDIUM":
            return "CONFIRM"

        elif risk == "HIGH":
            return "BLOCK"

    # -------------------------
    # 🚨 RESPONSE SYSTEM
    # -------------------------
    def respond(self, action):
        if action == "ALLOW":
            return "Access granted"

        elif action == "CONFIRM":
            return "Please confirm your identity"

        elif action == "BLOCK":
            return "Access denied. Potential threat detected"

    # -------------------------
    # 📝 LOGGING
    # -------------------------
    def log_event(self, event):
        self.logs.append({
            "event": event,
            "time": time.ctime()
        })

    def get_logs(self):
        return self.logs