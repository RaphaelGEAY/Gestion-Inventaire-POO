# App.py
# Interface graphique Tkinter adaptée : modèles (casque, plastron, bouclier, epee, hache, pioche,
# amulette, totem, bois, métal, flèches) + Inventaire / Coffre

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

from Services.Gestion_inventaire import GestionInventaire
from Domain.Decorator import EnchantementDegats, EnchantementResistance
from Domain.Factory import Fabrique

# -----------------------------
# Initialisation métier
# -----------------------------
gi = GestionInventaire()
fab = Fabrique()

# créer conteneurs de base (si déjà existants, la méthode les retourne/réutilise)
gi.creer_conteneur("Inventaire")
gi.creer_conteneur("Coffre")

def remplir_objets_defaut():
    """Ajoute les objets demandés dans Inventaire et Coffre via la fabrique."""
    # Inventaire
    cont_inv = gi.obtenir_conteneur("Inventaire")
    if cont_inv is None:
        cont_inv = gi.creer_conteneur("Inventaire")

    cont_coffre = gi.obtenir_conteneur("Coffre")
    if cont_coffre is None:
        cont_coffre = gi.creer_conteneur("Coffre")

    # items inventaire (modele, quantite, emplacement)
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
        obj = fab.creer_par_modele(modele, quantite)
        cont = gi.obtenir_conteneur(emplacement)
        if cont is None:
            cont = gi.creer_conteneur(emplacement)
        cont.ajouter(obj, obj.quantite)

# remplir au démarrage
remplir_objets_defaut()

# -----------------------------
# UI : logique
# -----------------------------

def obtenir_conteneur_selectionne() -> str:
    """Renvoie le nom du conteneur actuellement sélectionné."""
    return cont_var.get()

def rafraichir_liste():
    lst.delete(0, tk.END)
    nom = obtenir_conteneur_selectionne()
    cont = gi.obtenir_conteneur(nom)
    if cont is None:
        return
    for o in cont.get_tous():
        lst.insert(
            tk.END,
            f"{o.id} | {o.nom} x{o.quantite} ({o.__class__.__name__}) - meta:{o.meta}"
        )

def ajouter_modele(modele: str):
    """Ajoute un modèle via la fabrique dans le conteneur sélectionné.
    Demande la quantité si le modèle est une ressource/projectile."""
    nom_conteneur = obtenir_conteneur_selectionne()
    cont = gi.obtenir_conteneur(nom_conteneur)
    if cont is None:
        cont = gi.creer_conteneur(nom_conteneur)

    # demander une quantité pour ressources / projectiles, sinon par défaut 1
    q_default = 1
    if modele.lower() in ("bois", "metal", "fleches", "flèches", "fleche"):
        q = simpledialog.askinteger("Quantité", f"Quantité de {modele} à ajouter", parent=root, minvalue=1, initialvalue=10)
        if q is None:
            return
        q = int(q)
    else:
        q = simpledialog.askinteger("Quantité", f"Quantité de {modele} à ajouter", parent=root, minvalue=1, initialvalue=1)
        if q is None:
            return
        q = int(q)

    obj = fab.creer_par_modele(modele, q)
    cont.ajouter(obj, obj.quantite)
    rafraichir_liste()

def action_retirer():
    sel = lst.curselection()
    if not sel:
        return
    ligne = lst.get(sel[0])
    objet_id = ligne.split("|")[0].strip()
    try:
        q = simpledialog.askinteger("Retirer", "Quantité à retirer", parent=root, minvalue=1, initialvalue=1)
        if q is None:
            return
    except:
        return
    ok = gi.retirer_objet(obtenir_conteneur_selectionne(), objet_id, q)
    if not ok:
        messagebox.showerror("Erreur", "Impossible de retirer")
    rafraichir_liste()

def action_decorer_degats():
    cont = gi.obtenir_conteneur(obtenir_conteneur_selectionne())
    if cont is None:
        return
    sel = lst.curselection()
    if not sel:
        return
    ligne = lst.get(sel[0])
    objet_id = ligne.split("|")[0].strip()
    o = cont.objets.get(objet_id)
    if o is None:
        messagebox.showerror("Erreur", "Objet introuvable")
        return
    bonus = simpledialog.askinteger("Bonus dégâts", "Valeur bonus dégâts", parent=root, minvalue=1, initialvalue=1)
    if not bonus:
        return
    deco = EnchantementDegats(o, bonus)
    cont.objets[objet_id] = deco
    rafraichir_liste()

def action_decorer_resistance():
    cont = gi.obtenir_conteneur(obtenir_conteneur_selectionne())
    if cont is None:
        return
    sel = lst.curselection()
    if not sel:
        return
    ligne = lst.get(sel[0])
    objet_id = ligne.split("|")[0].strip()
    o = cont.objets.get(objet_id)
    if o is None:
        messagebox.showerror("Erreur", "Objet introuvable")
        return
    type_r = simpledialog.askstring("Type résistance", "Type (ex: feu, explosion)", parent=root)
    if not type_r:
        return
    val = simpledialog.askinteger("Valeur", "Valeur résistance", parent=root, minvalue=1, initialvalue=1)
    if not val:
        return
    deco = EnchantementResistance(o, type_r, val)
    cont.objets[objet_id] = deco
    rafraichir_liste()

def action_transferer():
    """Transfère la quantité choisie de l'objet sélectionné vers l'autre conteneur."""
    src = obtenir_conteneur_selectionne()
    dst = "Coffre" if src == "Inventaire" else "Inventaire"
    cont_src = gi.obtenir_conteneur(src)
    cont_dst = gi.obtenir_conteneur(dst)
    if cont_src is None or cont_dst is None:
        messagebox.showerror("Erreur", "Conteneur introuvable")
        return
    sel = lst.curselection()
    if not sel:
        return
    ligne = lst.get(sel[0])
    objet_id = ligne.split("|")[0].strip()

    try:
        q = simpledialog.askinteger("Transférer", f"Quantité à transférer vers {dst}", parent=root, minvalue=1, initialvalue=1)
        if q is None:
            return
    except:
        return

    ok = gi.transferer(src, dst, objet_id, q)
    if not ok:
        messagebox.showerror("Erreur", "Transfert impossible")
    rafraichir_liste()

def action_sauvegarder():
    try:
        gi.sauvegarder(obtenir_conteneur_selectionne())
        messagebox.showinfo("Sauvegarde", "Sauvegarde effectuée")
    except Exception as e:
        messagebox.showerror("Erreur sauvegarde", str(e))

def action_charger():
    cont = gi.charger()
    if cont:
        messagebox.showinfo("Chargement", f"Conteneur chargé: {cont.nom}")
    else:
        messagebox.showinfo("Chargement", "Pas de fichier trouvé")
    rafraichir_liste()

def action_alertes():
    a = gi.verifier_alertes()
    if not a:
        messagebox.showinfo("Alertes", "Aucune alerte")
    else:
        messagebox.showwarning("Alertes", "\n".join(a))

# -----------------------------
# UI : construction
# -----------------------------
root = tk.Tk()
root.title("Système de Gestion d'Inventaire - Démo")

# Top frame : sélection conteneur + quick add modèles
frm_top = ttk.Frame(root, padding=8)
frm_top.pack(fill=tk.X)

ttk.Label(frm_top, text="Conteneur :").grid(column=0, row=0, sticky=tk.W)
cont_var = tk.StringVar(value="Inventaire")
ttk.Combobox(frm_top, textvariable=cont_var, values=["Inventaire", "Coffre"], state="readonly", width=15).grid(column=1, row=0, padx=6)

# Quick-add boutons (ligne 1)
btn_frame1 = ttk.Frame(frm_top)
btn_frame1.grid(column=0, row=1, columnspan=4, pady=6, sticky=tk.W)

ttk.Label(btn_frame1, text="Ajout rapide :").grid(column=0, row=0, padx=(0,8))
# ligne d'objets équipement / ornement
ttk.Button(btn_frame1, text="Casque", command=lambda: ajouter_modele("casque")).grid(column=1, row=0, padx=2)
ttk.Button(btn_frame1, text="Plastron", command=lambda: ajouter_modele("plastron")).grid(column=2, row=0, padx=2)
ttk.Button(btn_frame1, text="Bouclier", command=lambda: ajouter_modele("bouclier")).grid(column=3, row=0, padx=2)
ttk.Button(btn_frame1, text="Épée", command=lambda: ajouter_modele("epee")).grid(column=4, row=0, padx=2)
ttk.Button(btn_frame1, text="Hache", command=lambda: ajouter_modele("hache")).grid(column=5, row=0, padx=2)
ttk.Button(btn_frame1, text="Pioche", command=lambda: ajouter_modele("pioche")).grid(column=6, row=0, padx=2)
ttk.Button(btn_frame1, text="Amulette", command=lambda: ajouter_modele("amulette")).grid(column=7, row=0, padx=2)
ttk.Button(btn_frame1, text="Totem", command=lambda: ajouter_modele("totem")).grid(column=8, row=0, padx=2)

# ligne de ressources
btn_frame2 = ttk.Frame(frm_top)
btn_frame2.grid(column=0, row=2, columnspan=4, pady=4, sticky=tk.W)
ttk.Button(btn_frame2, text="Bois", command=lambda: ajouter_modele("bois")).grid(column=1, row=0, padx=2)
ttk.Button(btn_frame2, text="Métal", command=lambda: ajouter_modele("metal")).grid(column=2, row=0, padx=2)
ttk.Button(btn_frame2, text="Flèches", command=lambda: ajouter_modele("fleches")).grid(column=3, row=0, padx=2)

# Middle frame : liste
frm_mid = ttk.Frame(root, padding=8)
frm_mid.pack(fill=tk.BOTH, expand=True)

lst = tk.Listbox(frm_mid, width=120, height=18)
lst.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
scroll = ttk.Scrollbar(frm_mid, orient=tk.VERTICAL, command=lst.yview)
scroll.pack(side=tk.RIGHT, fill=tk.Y)
lst.config(yscrollcommand=scroll.set)

# Bottom frame : actions
frm_bot = ttk.Frame(root, padding=8)
frm_bot.pack(fill=tk.X)

ttk.Button(frm_bot, text="Retirer", command=action_retirer).pack(side=tk.LEFT, padx=4)
ttk.Button(frm_bot, text="Transférer → autre", command=action_transferer).pack(side=tk.LEFT, padx=4)
ttk.Button(frm_bot, text="Décorer +Dégâts", command=action_decorer_degats).pack(side=tk.LEFT, padx=4)
ttk.Button(frm_bot, text="Décorer +Résistance", command=action_decorer_resistance).pack(side=tk.LEFT, padx=4)
ttk.Button(frm_bot, text="Sauvegarder", command=action_sauvegarder).pack(side=tk.LEFT, padx=4)
ttk.Button(frm_bot, text="Charger", command=action_charger).pack(side=tk.LEFT, padx=4)
ttk.Button(frm_bot, text="Voir alertes", command=action_alertes).pack(side=tk.LEFT, padx=4)

# Rafraîchir quand on change de conteneur
def on_change_conteneur(event=None):
    rafraichir_liste()

cont_combobox = None
# lier la mise à jour au combobox
for widget in frm_top.winfo_children():
    if isinstance(widget, ttk.Combobox):
        cont_combobox = widget
        widget.bind("<<ComboboxSelected>>", on_change_conteneur)
        break

# initial refresh
rafraichir_liste()
root.mainloop()
