from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any
from .produit import Produit

@dataclass
class ItemInventaire:
    produit: Produit
    quantite: int = 0
    emplacement: str | None = None
    proprietes: Dict[str, Any] = field(default_factory=dict)
    derniere_maj: datetime = field(default_factory=datetime.utcnow)

    def changer_quantite(self, delta: int):
        if self.quantite + delta < 0:
            raise ValueError("La quantité ne peut pas être négative.")
        self.quantite += delta
        self.derniere_maj = datetime.utcnow()
