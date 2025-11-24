import json
from pathlib import Path
from Domain.interfaces import IInventaireRepository
from Domain.produit import Produit
from Domain.item_inventaire import ItemInventaire

class RepositoryJSON(IInventaireRepository):
    def __init__(self, chemin: str):
        self.fichier = Path(chemin)
        if not self.fichier.exists():
            self.fichier.write_text("[]")

    def _charger(self):
        return json.loads(self.fichier.read_text())

    def _sauver(self, data):
        self.fichier.write_text(json.dumps(data, indent=2))

    def obtenir(self, produit_id, emplacement=None):
        data = self._charger()
        for d in data:
            if d["produit"]["id"] == produit_id and d["emplacement"] == (emplacement or "default"):
                produit = Produit(**d["produit"])
                return ItemInventaire(
                    produit,
                    d["quantite"],
                    d["emplacement"],
                    d["proprietes"]
                )
        return None

    def sauvegarder(self, item):
        data = self._charger()
        data = [d for d in data if not (d["produit"]["id"] == item.produit.id and d["emplacement"] == (item.emplacement or "default"))]

        data.append({
            "produit": item.produit.__dict__,
            "quantite": item.quantite,
            "emplacement": item.emplacement or "default",
            "proprietes": item.proprietes
        })
        self._sauver(data)

    def tout(self):
        data = self._charger()
        return [
            ItemInventaire(
                Produit(**d["produit"]),
                d["quantite"],
                d["emplacement"],
                d["proprietes"]
            ) for d in data
        ]
