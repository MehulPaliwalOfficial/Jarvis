class Planner:
    def create_plan(self, prompt: str, intelligence: dict):
        return {
            "name": prompt.replace(" ", "_")[:30],
            "goal": prompt,
            "domain": intelligence["domain"],
            "complexity": intelligence["complexity"],
            "features": self.extract_features(prompt)
        }

    def extract_features(self, prompt):
        features = []

        if "login" in prompt:
            features.append("auth")
        if "dashboard" in prompt:
            features.append("dashboard")
        if "chat" in prompt:
            features.append("chat")

        return features