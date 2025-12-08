# Services/Gestion_inventaire.py
import json
import os

class Conteneur:
    def __init__(self, nom):
        self.nom = nom
        self.objets = {}

    def ajouter(self, obj, quantite=1):
        if obj.id in self.objets:
            self.objets[obj.id].quantite += quantite
        else:
            self.objets[obj.id] = obj
            obj.quantite = quantite

    def get_tous(self):
        return list(self.objets.values())

    def retirer(self, obj_id, quantite):
        if obj_id in self.objets:
            if self.objets[obj_id].quantite >= quantite:
                self.objets[obj_id].quantite -= quantite
                if self.objets[obj_id].quantite == 0:
                    del self.objets[obj_id]
                return True
        return False

class GestionInventaire:
    def __init__(self):
        # dictionnaire conteneur_name -> Conteneur
        self.conteneurs = {}

    # --- Conteneurs ---
    def creer_conteneur(self, nom):
        if nom in self.conteneurs:
            raise ValueError(f"Le conteneur '{nom}' existe déjà.")
        self.conteneurs[nom] = Conteneur(nom)
        return self.conteneurs[nom]

    def obtenir_conteneur(self, nom):
        return self.conteneurs.get(nom)

    def lister_conteneurs(self):
        return list(self.conteneurs.keys())

    def supprimer_conteneur(self, nom):
        if nom in self.conteneurs:
            del self.conteneurs[nom]
        else:
            raise KeyError(f"Le conteneur '{nom}' n'existe pas.")

    # --- Gestion objets ---
    def ajouter_objet(self, conteneur_nom, obj, quantite=1):
        """Ajoute un objet dans un conteneur existant ou le crée."""
        cont = self.obtenir_conteneur(conteneur_nom)
        if cont is None:
            cont = self.creer_conteneur(conteneur_nom)
        cont.ajouter(obj, quantite)

    def retirer_objet(self, conteneur_nom, obj_id, quantite):
        cont = self.obtenir_conteneur(conteneur_nom)
        if cont:
            return cont.retirer(obj_id, quantite)
        return False

    # --- Sauvegarde / Chargement (via StockageJSON) ---
    def sauvegarder_tout(self):
        """Sauvegarde tous les conteneurs dans Stockage.json (temps réel)."""
        from Infrastructure.Stockage_json import StockageJSON
        stockage = StockageJSON("Stockage.json")
        stockage.sauvegarder_tous(self)
    
    def charger_tout(self):
        """Charge tous les conteneurs depuis Stockage.json."""
        from Infrastructure.Stockage_json import StockageJSON
        stockage = StockageJSON("Stockage.json")
        stockage.charger_tous(self)
    
    # Méthodes compatibles (peuvent être appelées mais font juste un sauvegarder_tout)
    def sauvegarder(self, conteneur_nom=None):
        """Pour compatibilité, sauvegarde tous les conteneurs."""
        self.sauvegarder_tout()
    
    def charger(self, conteneur_nom=None):
        """Pour compatibilité, charge tous les conteneurs."""
        self.charger_tout()
