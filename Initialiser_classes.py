# initialiser_donnees.py
# Script d'initialisation : crée objets et conteneurs de départ

# !! Si tes modules sont en minuscules, remplace les imports par :
# from services.gestion_inventaire import GestionInventaire

from Services.Gestion_inventaire import GestionInventaire
from Domain.Factory import Fabrique

def main():
    gi = GestionInventaire()
    fab = Fabrique()

    # Création des conteneurs
    inventaire = gi.creer_conteneur("Inventaire")
    coffre = gi.creer_conteneur("Coffre")

    # Helper pour ajouter via la fabrique puis personnaliser
    def add(modele, emplacement, nom_display=None, quantite=1, rarete=None, meta=None):
        obj = fab.creer_par_modele(modele, quantite)
        if nom_display:
            obj.nom = nom_display
        if rarete is not None:
            try:
                obj.rarete = rarete
            except Exception:
                obj.meta = getattr(obj, "meta", {})
                obj.meta["rarete"] = rarete
        if meta:
            obj.meta = getattr(obj, "meta", {})
            obj.meta.update(meta)
        gi.ajouter_objet(emplacement, obj, obj.quantite)

    # --- Armures (Casque, Plastron, Bouclier) ---
    add("casque", "Inventaire", "Casque en cuir", 1, "commun", meta={"resistances": {"physique": 2, "feu": 1}})
    add("plastron", "Inventaire", "Plastron en cuir", 1, "commun", meta={"resistances": {"physique": 5}})
    add("bouclier", "Coffre", "Bouclier en bois", 1, "commun", meta={"resistances": {"physique": 3, "explosion": 1}})

    # --- Outils / Équipements (Épée, Hache, Pioche) ---
    add("epee", "Inventaire", "Épée de fer", 1, "rare", meta={"degats": 10})
    add("hache", "Inventaire", "Hache de bois", 1, "commun", meta={"degats": 8})
    add("pioche", "Coffre", "Pioche basique", 1, "commun", meta={"degats": 5})

    # --- Ornements (Amulette, Totem) ---
    add("amulette", "Inventaire", "Amulette simple", 1, "commun")
    add("totem", "Coffre", "Totem ancien", 1, "epique", meta={"description": "Totem rituélique — mystérieux"})

    # --- Ressources (Bois, Métal) ---
    add("bois", "Inventaire", "Bois (bûches)", 50, "commun")
    add("metal", "Inventaire", "Métal (lingots)", 30, "commun")

    # --- Projectiles (Flèches) ---
    add("fleches", "Inventaire", "Flèches", 100, "commun", meta={"vitesse": 50})

    # Sauvegarde optionnelle (sauvegarde les conteneurs)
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
            print(f" - {o.nom} (id={o.id}) x{o.quantite} [{o.__class__.__name__}] meta={getattr(o, 'meta', {})}")
        print()

if __name__ == "__main__":
    main()
