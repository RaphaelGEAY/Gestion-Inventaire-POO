from dataclasses import dataclass
import uuid

@dataclass(frozen=True)
class Categorie:
    id: str
    nom: str
    parent_id: str | None = None

    @staticmethod
    def creer(nom: str, parent_id: str | None = None):
        return Categorie(id=str(uuid.uuid4()), nom=nom, parent_id=parent_id)
