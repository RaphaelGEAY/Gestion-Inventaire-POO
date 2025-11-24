from Domain.interfaces import IObservateur

class ObservateurConsole(IObservateur):
    def notifier(self, event: str, data: dict):
        print(f"[EVENT] {event} -> {data}")
