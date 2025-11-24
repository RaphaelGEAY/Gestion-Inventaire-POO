from Infrastructure.repo_memoire import RepositoryMemoire
from Infrastructure.observateurs import ObservateurConsole
from Infrastructure.adapteurs import AdapteurFictif

from Services.service_inventaire import ServiceInventaire
from Services.fabriques import FabriqueProduit
from Services.decorateurs import ajouter_enchantement
from Domain.item_inventaire import ItemInventaire
from Domain.produit import Produit

import sys

repo = RepositoryMemoire()
observateur = ObservateurConsole()
adapteur_externe = AdapteurFictif()

service = ServiceInventaire(repo, observateur, adapteur_externe)

epee = FabriqueProduit.objet_jeu(
    sku="SWORD001",
    nom="Épée de fer",
    rarete="COMMUNE",
    niveau=1
)

service.ajouter_stock(epee, 10, emplacement="coffre")

item = repo.obtenir(epee.id, "coffre")
if item is None:
    item = ItemInventaire(produit=epee, quantite=10, emplacement="coffre")
    repo.sauvegarder(item)

ajouter_enchantement(item, "Flamme", 2)
repo.sauvegarder(item)

service.retirer_stock(epee, 3, "coffre")
