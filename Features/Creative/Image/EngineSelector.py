class EngineSelector:

    def __init__(self, local, stability, openai):
        self.local = local
        self.stability = stability
        self.openai = openai

    def select(self):

        engines = []

        # LOCAL FIRST
        if self.local and self.local.available():
            engines.append(("local", self.local))

        # STABILITY SECOND
        if self.stability:
            engines.append(("stability", self.stability))

        # OPENAI LAST
        if self.openai:
            engines.append(("openai", self.openai))

        return engines