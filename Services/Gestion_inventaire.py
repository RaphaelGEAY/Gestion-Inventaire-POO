# Services/gestion_inventaire.py
# Logique métier : gestion des conteneurs, opérations, alertes (sans observer et SANS singleton)

from Domain.Conteneur import Conteneur
from Infrastructure.Stockage_json import StockageJSON
from Domain.Factory import Fabrique
from Services.Validation import valider_quantite

class GestionInventaire:
    """Gestionnaire simple, non-singleton."""
    def __init__(self):
        self.conteneurs: dict[str, Conteneur] = {}
        self.fabrique = Fabrique()
        self.stockage = StockageJSON()
        # seuils d'alerte simples par objet id (facultatif)
        self.seuils: dict[str, int] = {}

    def creer_conteneur(self, nom: str) -> Conteneur:
        cont = Conteneur(nom)
        self.conteneurs[nom] = cont
        return cont

    def obtenir_conteneur(self, nom: str):
        return self.conteneurs.get(nom)

    def ajouter_objet(self, nom_conteneur: str, type_obj: str, nom: str,
                      rarete: str = "commun", quantite: int = 1, meta=None):
        q = valider_quantite(quantite)
        cont = self.conteneurs.get(nom_conteneur)
        if not cont:
            cont = self.creer_conteneur(nom_conteneur)
        o = self.fabrique.creer(type_obj, nom, rarete, q, meta)
        cont.ajouter(o, q)
        return o

    def retirer_objet(self, nom_conteneur: str, objet_id: str, quantite: int = 1) -> bool:
        q = valider_quantite(quantite)
        cont = self.conteneurs.get(nom_conteneur)
        if not cont:
            return False
        return cont.retirer(objet_id, q)

    def transferer(self, source: str, destination: str, objet_id: str, quantite: int = 1) -> bool:
        q = valider_quantite(quantite)
        cont_src = self.conteneurs.get(source)
        cont_dst = self.conteneurs.get(destination)
        if not cont_src or not cont_dst:
            return False
        if objet_id not in cont_src.objets:
            return False
        o = cont_src.objets[objet_id]
        if o.quantite < q:
            return False

        cont_src.retirer(objet_id, q)

        # recréer une instance identique via la fabrique
        od = o.to_dict()
        od["quantite"] = q
        o_replique = self.fabrique.creer_depuis_dict(od)
        cont_dst.ajouter(o_replique, q)
        return True

    def sauvegarder(self, nom_conteneur: str):
        cont = self.conteneurs.get(nom_conteneur)
        if not cont:
            raise ValueError("Conteneur introuvable")
        self.stockage.sauvegarder_conteneur(cont)

    def charger(self):
        cont = self.stockage.charger_conteneur(fabrique=self.fabrique)
        if cont:
            self.conteneurs[cont.nom] = cont
            return cont
        return None

    def definir_seuil(self, objet_id: str, seuil: int):
        self.seuils[objet_id] = int(seuil)

    def verifier_alertes(self):
        """Retourne liste de messages d'alerte selon seuils."""
        alertes = []
        for cont in self.conteneurs.values():
            for o in cont.get_tous():
                s = self.seuils.get(o.id)
                if s is not None and o.quantite <= s:
                    alertes.append(
                        f"Alerte: {o.nom} dans {cont.nom} atteint le seuil "
                        f"({o.quantite} ≤ {s})"
                    )
        return alertes
