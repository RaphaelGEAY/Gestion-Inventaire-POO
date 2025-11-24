from Infrastructure.repo_memoire import RepositoryMemoire
from Infrastructure.observateurs import ObservateurConsole
from Infrastructure.adapteurs import AdapteurFictif

from Services.service_inventaire import ServiceInventaire
from Services.fabriques import FabriqueProduit
from Services.decorateurs import ajouter_enchantement
from Domain.item_inventaire import ItemInventaire


def afficher_item(item: ItemInventaire, index: int | None = None):
    idx = f"[{index}] " if index is not None else ""
    p = item.produit
    enchants = item.proprietes.get("enchants", [])
    print(f"{idx}SKU: {p.sku} | Nom: {p.nom} | Qté: {item.quantite} | Emplacement: {item.emplacement} | Props: {p.meta} | Enchants: {enchants}")


def choisir_item(repo: RepositoryMemoire):
    items = repo.tout()
    if not items:
        print("Aucun item dans l'inventaire.")
        return None
    for i, it in enumerate(items):
        afficher_item(it, i)
    try:
        sel = input("Choisir un index d'item (ou Entrée pour annuler): ").strip()
        if sel == "":
            return None
        idx = int(sel)
        return items[idx]
    except (ValueError, IndexError):
        print("Sélection invalide.")
        return None


def main():
    repo = RepositoryMemoire()
    observateur = ObservateurConsole()
    adapteur_externe = AdapteurFictif()

    service = ServiceInventaire(repo, observateur, adapteur_externe)

    # boucle principale
    while True:
        print("\n--- Menu Inventaire ---")
        print("1: Ajouter produit et stock")
        print("2: Lister l'inventaire")
        print("3: Retirer du stock")
        print("4: Ajouter un enchantement à un item")
        print("5: Quitter")
        choix = input("Choix: ").strip()

        if choix == "1":
            # Création d'un objet de jeu via la fabrique
            sku = input("SKU: ").strip()
            nom = input("Nom: ").strip()
            rarete = input("Rareté (COMMUNE/Rare/...): ").strip() or "COMMUNE"
            try:
                niveau = int(input("Niveau (int): ").strip() or "1")
            except ValueError:
                niveau = 1
            try:
                quant = int(input("Quantité à ajouter: ").strip() or "0")
            except ValueError:
                print("Quantité invalide.")
                continue
            emplacement = input("Emplacement (optionnel): ").strip() or None

            produit = FabriqueProduit.objet_jeu(sku=sku, nom=nom, rarete=rarete, niveau=niveau)
            service.ajouter_stock(produit, quant, emplacement=emplacement)
            print("Produit ajouté / stock mis à jour.")

        elif choix == "2":
            items = repo.tout()
            if not items:
                print("Inventaire vide.")
            for it in items:
                afficher_item(it)

        elif choix == "3":
            item = choisir_item(repo)
            if not item:
                continue
            try:
                q = int(input(f"Quantité à retirer (disponible {item.quantite}): ").strip())
            except ValueError:
                print("Quantité invalide.")
                continue
            try:
                service.retirer_stock(item.produit, q, emplacement=item.emplacement)
                print("Retrait effectué.")
            except Exception as e:
                print(f"Erreur: {e}")

        elif choix == "4":
            item = choisir_item(repo)
            if not item:
                continue
            nom_ench = input("Nom de l'enchantement: ").strip()
            try:
                puissance = int(input("Puissance (int): ").strip())
            except ValueError:
                print("Puissance invalide.")
                continue
            ajouter_enchantement(item, nom_ench, puissance)
            repo.sauvegarder(item)
            print("Enchantement ajouté.")

        elif choix == "5":
            print("Quitte...")
            break
        else:
            print("Choix invalide.")


if __name__ == "__main__":
    main()
