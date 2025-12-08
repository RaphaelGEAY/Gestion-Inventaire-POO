# initialiser_donnees.py
# Script d'initialisation : crée objets et conteneurs de départ

# !! Si tes modules sont en minuscules, remplace les imports par :
# from services.gestion_inventaire import GestionInventaire

from Services.Gestion_inventaire import GestionInventaire

def main():
    gi = GestionInventaire()

    # Création des conteneurs
    inventaire = gi.creer_conteneur("Inventaire")
    coffre = gi.creer_conteneur("Coffre")

    # --- Armures (Casque, Plastron, Bouclier) ---
    # on fournit des résistances en meta
    gi.ajouter_objet("Inventaire", "armure", "Casque en cuir", "commun", 1,
                    meta={"resistances": {"physique": 2, "feu": 1}})
    gi.ajouter_objet("Inventaire", "armure", "Plastron en cuir", "commun", 1,
                    meta={"resistances": {"physique": 5}})
    gi.ajouter_objet("Coffre", "armure", "Bouclier en bois", "commun", 1,
                    meta={"resistances": {"physique": 3, "explosion": 1}})

    # --- Outils / Équipements (Épée, Hache, Pioche) ---
    gi.ajouter_objet("Inventaire", "outil", "Épée de fer", "rare", 1,
                    meta={"degats": 10})
    gi.ajouter_objet("Inventaire", "outil", "Hache de bois", "commun", 1,
                    meta={"degats": 8})
    gi.ajouter_objet("Coffre", "outil", "Pioche basique", "commun", 1,
                    meta={"degats": 5})

    # --- Ornements (Amulette, Totem) ---
    gi.ajouter_objet("Inventaire", "ornement", "Amulette simple", "commun", 1)
    gi.ajouter_objet("Coffre", "ornement", "Totem ancien", "epique", 1,
                    meta={"description": "Totem rituélique — mystérieux"})

    # --- Ressources (Bois, Métal) ---
    gi.ajouter_objet("Inventaire", "ressource", "Bois (bûches)", "commun", 50)
    gi.ajouter_objet("Inventaire", "ressource", "Métal (lingots)", "commun", 30)

    # --- Projectiles (Flèches) ---
    gi.ajouter_objet("Inventaire", "projectile", "Flèches", "commun", 100,
                    meta={"vitesse": 50})

    # Sauvegarde optionnelle (sauvegarde le conteneur "Inventaire")
    try:
        gi.sauvegarder("Inventaire")
        gi.sauvegarder("Coffre")
    except Exception as e:
        print("Attention, sauvegarde impossible :", e)

    # Afficher résumé
    print("\n=== Résumé des conteneurs créés ===\n")
    for nom in ["Inventaire", "Coffre"]:
        cont = gi.obtenir_conteneur(nom)
        if cont is None:
            print(f"{nom} : (introuvable)")
            continue
        print(f"Conteneur : {nom}")
        for o in cont.get_tous():
            print(f" - {o.nom} (id={o.id}) x{o.quantite} [{o.__class__.__name__}] meta={o.meta}")
        print()

if __name__ == "__main__":
    main()
