import time


class AuthManager:
    def __init__(self):
        self.authenticated = False
        self.last_verified = 0
        self.session_duration = 300  # seconds

    def authenticate(self, face_ok, voice_ok):
        if face_ok and voice_ok:
            self.authenticated = True
            self.last_verified = time.time()
            return True
        return False

    def is_authenticated(self):
        if not self.authenticated:
            return False

        if time.time() - self.last_verified > self.session_duration:
            self.authenticated = False
            return False

        return True

    def refresh(self):
        self.last_verified = time.time()

    def invalidate(self):
        self.authenticated = False