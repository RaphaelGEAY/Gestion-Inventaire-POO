import uuid
from typing import Dict, Any

class Objet:
    """Classe de base pour tous les objets."""
    def __init__(self, id: str | None, nom: str, rarete: str, quantite: int = 1, meta: Dict[str, Any] | None = None):
        self.id = id or str(uuid.uuid4())
        self.nom = nom
        self.rarete = rarete
        self.quantite = int(quantite)
        self.meta = meta or {}

    def to_dict(self) -> Dict[str, Any]:
        return {
            "classe": self.__class__.__name__,
            "id": self.id,
            "nom": self.nom,
            "rarete": self.rarete,
            "quantite": self.quantite,
            "meta": self.meta,
        }
