class VoiceAuth:
    def __init__(self):
        self.owner_voice = "owner_voice_signature"

    def verify(self, voice_input):
        # Replace with real model later
        return voice_input == self.owner_voice