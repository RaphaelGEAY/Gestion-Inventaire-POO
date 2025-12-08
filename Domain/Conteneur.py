# Domain/conteneur.py
# Inventaire / Coffre : conteneurs d'objets

from typing import Dict
from .Objet import Objet

class Conteneur:
    """Conteneur générique qui contient des objets par id."""
    def __init__(self, nom: str):
        self.nom = nom
        self.objets: Dict[str, Objet] = {}

    def ajouter(self, objet: Objet, quantite: int = 1):
        if objet.id in self.objets:
            self.objets[objet.id].quantite += quantite
        else:
            objet.quantite = quantite
            self.objets[objet.id] = objet

    def retirer(self, objet_id: str, quantite: int = 1) -> bool:
        if objet_id not in self.objets:
            return False
        o = self.objets[objet_id]
        if o.quantite < quantite:
            return False
        o.quantite -= quantite
        if o.quantite == 0:
            del self.objets[objet_id]
        return True

    def get_tous(self):
        return list(self.objets.values())

    def trouver_par_nom(self, nom: str):
        return [o for o in self.objets.values() if o.nom.lower() == nom.lower()]

    def to_dict(self):
        return {
            "nom": self.nom,
            "objets": [o.to_dict() for o in self.objets.values()]
        }

    @classmethod
    def from_dict(cls, d: dict, fabrique=None):
        cont = cls(d.get("nom", "Conteneur"))
        for od in d.get("objets", []):
            if fabrique:
                o = fabrique.creer_depuis_dict(od)
            else:
                # fallback basique : Objet générique
                from .Objet import Objet
                o = Objet.from_dict(od)
            cont.ajouter(o, o.quantite)
        return cont
