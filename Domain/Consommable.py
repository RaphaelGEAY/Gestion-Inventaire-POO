# Domain/consommable.py
# Consommables : potions, nourriture

from .Objet import Objet

class Consommable(Objet):
    def __init__(self, id, nom, rarete, quantite=1, effet: str | None = None, meta=None):
        super().__init__(id, nom, rarete, quantite, meta)
        self.effet = effet
        if effet:
            self.meta.setdefault("effet", effet)

    def to_dict(self):
        d = super().to_dict()
        if self.effet:
            d["meta"]["effet"] = self.effet
        return d
