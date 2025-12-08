# Infrastructure/stockage_json.py
# Persistance centralisée dans un seul fichier JSON (Stockage.json)

import json
import os
from typing import Dict, Any, List
from pathlib import Path

class StockageJSON:
    """Gère la sauvegarde/chargement de tous les conteneurs dans un seul fichier Stockage.json."""
    
    def __init__(self, chemin_fichier: str = "Stockage.json"):
        self.chemin = chemin_fichier
    
    def sauvegarder_tous(self, gestion_inventaire):
        """
        Sauvegarde tous les conteneurs dans Stockage.json.
        Effectuée en temps réel à chaque modification.
        """
        all_data = {}
        for nom_conteneur in gestion_inventaire.lister_conteneurs():
            cont = gestion_inventaire.obtenir_conteneur(nom_conteneur)
            if cont:
                cont_data = {}
                for o in cont.get_tous():
                    cont_data[o.id] = {
                        "nom": o.nom,
                        "quantite": o.quantite,
                        "classe": o.__class__.__name__,
                        "meta": getattr(o, "meta", {}),
                        "rarete": getattr(o, "rarete", ""),
                    }
                all_data[nom_conteneur] = cont_data
        
        os.makedirs(os.path.dirname(self.chemin) or ".", exist_ok=True)
        with open(self.chemin, "w", encoding="utf-8") as f:
            json.dump(all_data, f, ensure_ascii=False, indent=2)
    
    def charger_tous(self, gestion_inventaire):
        """
        Charge tous les conteneurs depuis Stockage.json.
        """
        if not os.path.exists(self.chemin):
            return
        
        try:
            with open(self.chemin, "r", encoding="utf-8") as f:
                all_data = json.load(f)
        except Exception:
            return
        
        from Domain.Factory import Fabrique
        fab = Fabrique()
        
        for conteneur_nom, cont_data in all_data.items():
            cont = gestion_inventaire.obtenir_conteneur(conteneur_nom)
            if cont is None:
                cont = gestion_inventaire.creer_conteneur(conteneur_nom)
            
            for obj_id, info in cont_data.items():
                modele = info.get("nom", "").lower()
                quant = info.get("quantite", 1)
                obj = fab.creer_par_modele(modele, quant)
                obj.id = obj_id
                obj.meta = info.get("meta", {})
                obj.rarete = info.get("rarete", "")
                cont.ajouter(obj, obj.quantite)
