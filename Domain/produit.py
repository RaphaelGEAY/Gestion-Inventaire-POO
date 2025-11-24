from dataclasses import dataclass, field
from typing import Optional, Dict, Any
import uuid

@dataclass
class Produit:
    """Modèle pur représentant un produit."""
    id: str
    sku: str
    nom: str
    meta: Dict[str, Any] = field(default_factory=dict)

    @staticmethod
    def creer(sku: str, nom: str, meta: Optional[Dict[str, Any]] = None):
        return Produit(
            id=str(uuid.uuid4()),
            sku=sku,
            nom=nom,
            meta=meta or {}
        )