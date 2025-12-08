# Domain/equipement.py
# Equipements : Armure, Outil, Ornement

from .Objet import Objet
from typing import Dict, Any

class Equipement(Objet):
    def __init__(self, id, nom, rarete, quantite=1, meta=None):
        super().__init__(id, nom, rarete, quantite, meta or {})

class Armure(Equipement):
    """Armure avec résistances (dictionnaire : type->valeur)"""
    def __init__(self, id, nom, rarete, quantite=1, resistances: Dict[str, int] | None = None, meta=None):
        super().__init__(id, nom, rarete, quantite, meta)
        self.resistances = resistances or {}
        self.meta.setdefault("resistances", self.resistances)

    def to_dict(self):
        d = super().to_dict()
        d["meta"]["resistances"] = self.resistances
        return d

class Outil(Equipement):
    """Outil avec dégâts (int)"""
    def __init__(self, id, nom, rarete, quantite=1, degats: int = 0, meta=None):
        super().__init__(id, nom, rarete, quantite, meta)
        self.degats = int(degats)
        self.meta.setdefault("degats", self.degats)

    def to_dict(self):
        d = super().to_dict()
        d["meta"]["degats"] = self.degats
        return d

class Ornement(Equipement):
    """Ornement sans attributs particuliers par défaut"""
    def __init__(self, id, nom, rarete, quantite=1, meta=None):
        super().__init__(id, nom, rarete, quantite, meta)
