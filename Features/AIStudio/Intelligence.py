class Intelligence:
    def analyze(self, prompt: str):
        prompt = prompt.lower()

        complexity = "low"
        if any(x in prompt for x in ["full", "complete", "advanced", "system"]):
            complexity = "high"

        domain = "general"
        if "website" in prompt:
            domain = "web"
        elif "ai" in prompt or "chatbot" in prompt:
            domain = "ai"
        elif "app" in prompt:
            domain = "application"

        return {
            "complexity": complexity,
            "domain": domain
        }