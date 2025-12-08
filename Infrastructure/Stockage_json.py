# Infrastructure/stockage_json.py
# Persistance très simple en JSON

import json
from typing import Dict, Any
from pathlib import Path

class StockageJSON:
    def __init__(self, chemin_fichier: str = "Donnees_inventaire.json"):
        self.chemin = Path(chemin_fichier)

    def sauvegarder_conteneur(self, conteneur):
        data = conteneur.to_dict()
        with self.chemin.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def charger_conteneur(self, fabrique=None):
        if not self.chemin.exists():
            return None
        with self.chemin.open("r", encoding="utf-8") as f:
            data = json.load(f)
        # Conteneur.from_dict gère la reconstruction si on lui passe la fabrique
        from Domain.Conteneur import Conteneur
        return Conteneur.from_dict(data, fabrique=fabrique)
