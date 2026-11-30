class CapabilityLearner:

    def __init__(self):
        self.learned_capabilities = {}

    def learn(self, name, logic_function):
        self.learned_capabilities[name] = logic_function
        print(f"[Learner] Learned new capability: {name}")

    def execute(self, name, *args, **kwargs):
        if name not in self.learned_capabilities:
            return "[Learner] Capability not known"

        return self.learned_capabilities[name](*args, **kwargs)

    def list_learned(self):
        return list(self.learned_capabilities.keys())