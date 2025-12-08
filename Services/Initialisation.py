# Services/Initialisation.py

from Services.Gestion_inventaire import GestionInventaire
from Domain.Factory import Fabrique

class Initialisation:
    def __init__(self, gestion: GestionInventaire | None = None):
        self.gestion = gestion or GestionInventaire()
        self.fabrique = Fabrique()

    def initialiser_defaut(self):
        # créer conteneurs s'ils n'existent pas
        self.gestion.creer_conteneur("Inventaire")
        self.gestion.creer_conteneur("Coffre")

        # liste d'objets à ajouter dans l'inventaire (nom_modele, quantite, emplacement)
        items_inventaire = [
            ("casque", 1, "Inventaire"),
            ("plastron", 1, "Inventaire"),
            ("epee", 1, "Inventaire"),
            ("hache", 1, "Inventaire"),
            ("amulette", 1, "Inventaire"),
            ("bois", 50, "Inventaire"),
            ("metal", 30, "Inventaire"),
            ("fleches", 100, "Inventaire"),
        ]

        items_coffre = [
            ("bouclier", 1, "Coffre"),
            ("pioche", 1, "Coffre"),
            ("totem", 1, "Coffre"),
        ]

        for modele, quantite, emplacement in items_inventaire + items_coffre:
            obj = self.fabrique.creer_par_modele(modele, quantite)
            # la méthode ajouter_objet attend un type court (ex: "armure"/"outil"), nom, rarete, quantite, meta
            # on peut extraire la "classe" pour déterminer le type court — mais pour simplifier on ajoute l'objet directement
            cont = self.gestion.obtenir_conteneur(emplacement)
            if cont is None:
                cont = self.gestion.creer_conteneur(emplacement)
            # si l'objet a un id et est déjà une instance d'Objet, on peut l'ajouter directement :
            cont.ajouter(obj, obj.quantite)

        return True
