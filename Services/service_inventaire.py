from Domain.interfaces import IInventaireRepository, IObservateur, IAdapteurStockExterne
from Domain.item_inventaire import ItemInventaire

SEUIL_RUPTURE = 5

class ServiceInventaire:
    def __init__(self, repo: IInventaireRepository, observateur: IObservateur, adapteur: IAdapteurStockExterne | None = None):
        self.repo = repo
        self.observateur = observateur
        self.adapteur = adapteur

    def ajouter_stock(self, produit, quantite: int, emplacement: str | None = None):
        item = self.repo.obtenir(produit.id, emplacement)
        if item is None:
            item = ItemInventaire(produit=produit, quantite=0, emplacement=emplacement)
        item.changer_quantite(quantite)
        self.repo.sauvegarder(item)

        self.observateur.notifier("stock_ajoute", {
            "produit": produit.sku,
            "quantite": quantite,
            "emplacement": emplacement
        })

        if self.adapteur:
            self.adapteur.pousser_mise_a_jour(produit.sku, item.quantite)

        if item.quantite <= SEUIL_RUPTURE:
            self.observateur.notifier("rupture_proche", {
                "produit": produit.sku,
                "quantite": item.quantite
            })

    def retirer_stock(self, produit, quantite: int, emplacement: str | None = None):
        item = self.repo.obtenir(produit.id, emplacement)
        if not item:
            raise ValueError("Le produit n'existe pas dans cet emplacement.")
        item.changer_quantite(-quantite)
        self.repo.sauvegarder(item)

        self.observateur.notifier("stock_retiré", {
            "produit": produit.sku,
            "quantite": quantite,
            "emplacement": emplacement
        })

        if self.adapteur:
            self.adapteur.pousser_mise_a_jour(produit.sku, item.quantite)
