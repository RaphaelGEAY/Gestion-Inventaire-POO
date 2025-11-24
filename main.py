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
adapteur = AdapteurFictif()
service = ServiceInventaire(repo, observateur, adapteur)

produits: dict[str, Produit] = {}

def entree(msg: str) -> str:
    return input(msg).strip()

def afficher_aide_commande(numero: str):
    aides = {
        "1": "Créer un produit : Permet d'ajouter un nouvel objet ou produit à votre inventaire.\n"
             "Vous serez guidé pour choisir le type (jeu ou e-commerce), donner un SKU unique, un nom, et éventuellement des propriétés spécifiques.",
        "2": "Ajouter du stock : Augmente la quantité d'un produit existant dans un emplacement précis.\n"
             "Exemple : ajouter 5 épées dans le coffre.",
        "3": "Retirer du stock : Diminue la quantité d'un produit existant dans un emplacement.\n"
             "Exemple : retirer 2 potions rouges du magasin.",
        "4": "Décorer item : Ajouter un enchantement ou une propriété spéciale à un item déjà présent dans le stock.\n"
             "Exemple : donner un enchantement 'Flamme' à une épée.",
        "5": "Lister items : Affiche tous les items actuellement en stock avec leur quantité, emplacement et propriétés.",
        "6": "Quitter : Quitte l'application CLI."
    }
    print("\n--- AIDE ---")
    print(aides.get(numero, "Commande inconnue"))
    print("------------\n")

def creer_produit() -> Produit:
    print("\nCréation d’un nouveau produit.")
    print("Type de produit : 'jeu' pour un objet de jeu, 'ecom' pour un produit de boutique.")
    typ = entree("Type de produit (jeu/ecom) : ").lower()

    if typ.startswith("j"):
        print("\nCréation d’un objet pour un jeu vidéo.")
        print("SKU = identifiant unique du produit (ex: SWORD001)")
        sku = entree("SKU : ")
        nom = entree("Nom : ")
        rarete = entree("Rareté (COMMUNE, RARE, ÉPIQUE, etc.) : ")
        niveau_txt = entree("Niveau (nombre entier) : ")
        try:
            niveau = int(niveau_txt)
        except ValueError:
            niveau = 1
        p = FabriqueProduit.objet_jeu(sku, nom, rarete, niveau)
    else:
        print("\nCréation d’un produit pour e-commerce.")
        print("SKU = identifiant unique du produit (ex: POTION_ROUGE)")
        sku = entree("SKU : ")
        nom = entree("Nom : ")
        prix_txt = entree("Prix (nombre décimal) : ")
        categorie = entree("Catégorie (ex: boisson, armure) : ")
        try:
            prix = float(prix_txt)
        except ValueError:
            prix = 0.0
        p = FabriqueProduit.produit_ecommerce(sku, nom, prix, categorie)

    produits[p.sku] = p
    print(f"\nProduit créé : {p.nom} ({p.sku})")

    # Ajouter stock initial
    while True:
        print("\nAjout de stock initial pour ce produit.")
        q_txt = entree("Quantité initiale à ajouter : ")
        emplacement = entree("Emplacement du stock (ex: coffre, magasin) : ")
        try:
            q = int(q_txt)
            if q > 0:
                service.ajouter_stock(p, q, emplacement)
                print(f"{q} unités de {p.nom} ajoutées dans '{emplacement}'\n")
            break
        except Exception as e:
            print("Erreur :", e)
    return p

def obtenir_produit() -> Produit:
    if not produits:
        print("\nAucun produit existant. Veuillez en créer un d’abord.\n")
        return creer_produit()
    sku = entree("\nEntrer SKU du produit : ")
    if sku in produits:
        return produits[sku]
    print("Produit non trouvé.")
    choix = entree("Voulez-vous le créer ? (o/n) : ").lower()
    if choix == "o":
        return creer_produit()
    return obtenir_produit()

def ajouter_stock_cli():
    afficher_aide_commande("2")
    p = obtenir_produit()
    q_txt = entree("Quantité à ajouter : ")
    emplacement = entree("Emplacement : ")
    try:
        q = int(q_txt)
        service.ajouter_stock(p, q, emplacement)
        print(f"{q} unités de {p.nom} ajoutées dans '{emplacement}'\n")
    except Exception as e:
        print("Erreur :", e)

def retirer_stock_cli():
    afficher_aide_commande("3")
    p = obtenir_produit()
    q_txt = entree("Quantité à retirer : ")
    emplacement = entree("Emplacement : ")
    try:
        q = int(q_txt)
        service.retirer_stock(p, q, emplacement)
        print(f"{q} unités de {p.nom} retirées de '{emplacement}'\n")
    except Exception as e:
        print("Erreur :", e)

def decorer_item_cli():
    afficher_aide_commande("4")
    p = obtenir_produit()
    emplacement = entree("Emplacement : ")
    item = repo.obtenir(p.id, emplacement)
    if not item:
        print("Item introuvable dans cet emplacement. Ajoutez du stock d'abord.\n")
        return
    nom = entree("Nom de l'enchantement : ")
    puissance_txt = entree("Puissance : ")
    try:
        puissance = int(puissance_txt)
    except ValueError:
        puissance = 1
    ajouter_enchantement(item, nom, puissance)
    repo.sauvegarder(item)
    print(f"Enchantement '{nom}' ajouté avec puissance {puissance} à {p.nom} ({emplacement})\n")

def lister_items_cli():
    afficher_aide_commande("5")
    print("\n--- Liste des items en stock ---")
    items = repo.tout()
    if not items:
        print("Aucun item en stock.\n")
        return
    for it in items:
        prod = it.produit
        print(f"{prod.nom} ({prod.sku}) | q={it.quantite} | emplacement='{it.emplacement}' | propriétés={it.proprietes}")
    print("---------------------\n")

def menu_cli():
    print("\n=== INVENTAIRE CLI ===")
    print("1. Créer produit")
    print("2. Ajouter stock")
    print("3. Retirer stock")
    print("4. Décorer item")
    print("5. Lister items")
    print("6. Quitter\n")

def boucle_cli():
    while True:
        menu_cli()
        choix = entree("Choix > ")
        if choix == "1":
            afficher_aide_commande("1")
            creer_produit()
        elif choix == "2":
            ajouter_stock_cli()
        elif choix == "3":
            retirer_stock_cli()
        elif choix == "4":
            decorer_item_cli()
        elif choix == "5":
            lister_items_cli()
        elif choix == "6":
            print("\nAu revoir.\n")
            sys.exit(0)
        else:
            print("Choix invalide. Veuillez réessayer.\n")

if __name__ == "__main__":
    try:
        boucle_cli()
    except KeyboardInterrupt:
        print("\nInterruption. Au revoir.\n")
        sys.exit(0)
