from Domain.interfaces import IObservateur

class ObservateurConsole(IObservateur):
    def notifier(self, evenement: str, donnees: dict):
        print(f"[EVENT] {evenement} -> {donnees}")
