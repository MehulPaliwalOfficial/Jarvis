class CapabilityManager:

    def __init__(self):
        self.capabilities = {}
        self.metadata = {}

    def register(self, name, capability_obj, description=""):
        self.capabilities[name] = capability_obj
        self.metadata[name] = {
            "description": description,
            "usage_count": 0
        }
        print(f"[CapabilityManager] Registered: {name}")

    def execute(self, name, *args, **kwargs):
        if name not in self.capabilities:
            return f"[CapabilityManager] Capability '{name}' not found"

        self.metadata[name]["usage_count"] += 1
        print(f"[CapabilityManager] Executing: {name}")

        return self.capabilities[name].execute(*args, **kwargs)

    def list_capabilities(self):
        return list(self.capabilities.keys())

    def get_info(self, name):
        return self.metadata.get(name, "Not found")