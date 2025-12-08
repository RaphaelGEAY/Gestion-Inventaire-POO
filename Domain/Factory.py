# Domain/factory.py  (ajouter/adapter dans ta classe Fabrique existante)
from .Equipement import Armure, Outil, Ornement
from .Consommable import Consommable
from .Ressource import Ressource, Projectile
from .Objet import Objet
from typing import Dict, Any

class Fabrique:
    # ... tes méthodes existantes ...

    def creer_par_modele(self, modele: str, quantite: int = 1) -> Objet:
        """
        Crée un objet standard à partir d'un identifiant de modèle.
        Exemples de modele: 'casque', 'plastron', 'bouclier', 'epee', 'hache', 'pioche',
                           'amulette', 'totem', 'bois', 'metal', 'fleches'
        """
        m = modele.lower()
        if m == "casque":
            return Armure(None, "Casque", "commun", quantite, resistances={"physique": 2, "feu": 1})
        if m == "plastron":
            return Armure(None, "Plastron", "commun", quantite, resistances={"physique": 5})
        if m == "bouclier":
            return Armure(None, "Bouclier", "commun", quantite, resistances={"physique": 3, "explosion": 1})
        if m == "epee":
            return Outil(None, "Épée", "rare", quantite, degats=10)
        if m == "hache":
            return Outil(None, "Hache", "commun", quantite, degats=8)
        if m == "pioche":
            return Outil(None, "Pioche", "commun", quantite, degats=5)
        if m == "amulette":
            return Ornement(None, "Amulette", "commun", quantite)
        if m == "totem":
            return Ornement(None, "Totem", "epique", quantite, meta={"description":"Totem ancien"})
        if m == "bois":
            return Ressource(None, "Bois", "commun", quantite)
        if m == "metal":
            return Ressource(None, "Métal", "commun", quantite)
        if m in ("fleches", "flèches", "fleche"):
            return Projectile(None, "Flèches", "commun", quantite, vitesse=50)
        # fallback générique
        return Objet(None, modele, "commun", quantite, meta={})
