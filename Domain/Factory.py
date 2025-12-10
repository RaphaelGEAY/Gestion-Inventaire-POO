from .Equipement import Armure, Outil, Ornement
from .Consommable import Consommable
from .Ressource import Ressource, Projectile
from .Objet import Objet

class Fabrique:
    def creer_par_modele(self, modele: str, rarete = "commun", quantite: int = 1) -> Objet:
        """
        Crée un objet standard à partir d'un identifiant de modèle.
        Exemples de modele: 'casque', 'plastron', 'bouclier', 'epee', 'hache', 'pioche',
                           'amulette', 'totem', 'bois', 'metal', 'fleches'
        """
        if modele == "casque":
            return Armure(None, "Casque", rarete, quantite)
        if modele == "plastron":
            return Armure(None, "Plastron", rarete, quantite)
        if modele == "bouclier":
            return Armure(None, "Bouclier", rarete, quantite)
        if modele == "epee":
            return Outil(None, "Épée", rarete, quantite)
        if modele == "hache":
            return Outil(None, "Hache", rarete, quantite)
        if modele == "pioche":
            return Outil(None, "Pioche", rarete, quantite)
        if modele == "amulette":
            return Ornement(None, "Amulette", rarete, quantite)
        if modele == "totem":
            return Ornement(None, "Totem", rarete, quantite)
        if modele == "pomme":
            return Consommable(None, "Pomme", rarete, quantite)
        if modele == "Potion":
            return Consommable(None, "Potion", rarete, quantite)
        if modele == "bois":
            return Ressource(None, "Bois", rarete, quantite)
        if modele == "metal":
            return Ressource(None, "Métal", rarete, quantite)
        if modele == "fleches":
            return Projectile(None, "Flèches", rarete, quantite)
        
        # fallback générique
        return Objet(None, modele, rarete, quantite, meta={})
