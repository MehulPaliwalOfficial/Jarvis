class FaceAuth:
    def __init__(self):
        self.owner_face = "owner_face_encoding"

    def verify(self, face_input):
        # Replace with real model later
        return face_input == self.owner_face