class BaseCapability:

    def __init__(self, name):
        self.name = name

    def execute(self, *args, **kwargs):
        raise NotImplementedError("Execute method must be implemented")

    def info(self):
        return {
            "name": self.name,
            "type": self.__class__.__name__
        }