# Domain/ressource.py
# Ressources et projectiles

from .Objet import Objet

class Ressource(Objet):
    def __init__(self, id, nom, rarete, quantite=1, meta=None):
        super().__init__(id, nom, rarete, quantite, meta)

class Projectile(Ressource):
    def __init__(self, id, nom, rarete, quantite=1, vitesse: int = 0, meta=None):
        super().__init__(id, nom, rarete, quantite, meta)
        self.vitesse = int(vitesse)
        self.meta.setdefault("vitesse", self.vitesse)

    def to_dict(self):
        d = super().to_dict()
        d["meta"]["vitesse"] = self.vitesse
        return d
