class FeedbackSystem:
    def receive(self, connection):
        try:
            return connection.receive()
        except:
            return "No feedback"