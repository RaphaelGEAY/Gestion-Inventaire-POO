# App.py
# Interface Tkinter — sauvegarde auto, choix quantité & rareté, panneau de décoration (sélection requise)
from Services.Gestion_inventaire import GestionInventaire
from Domain.Decorator import EnchantementDegats, EnchantementResistance
from Domain.Factory import Fabrique

import tkinter as tk
from tkinter import ttk, messagebox

# -----------------------------
# Initialisation métier
# -----------------------------
gi = GestionInventaire()
fab = Fabrique()

# créer conteneurs de base
gi.creer_conteneur("Inventaire")
gi.creer_conteneur("Coffre")

# mapping lisible -> modèle passé à la fabrique
MODELE_MAP = {
    "Casque": "casque",
    "Plastron": "plastron",
    "Bouclier": "bouclier",
    "Épée": "epee",
    "Hache": "hache",
    "Pioche": "pioche",
    "Amulette": "amulette",
    "Totem": "totem",
    "Bois": "bois",
    "Métal": "metal",
    "Flèches": "fleches",
}

SOUSTYPES = {
    "Armure": ["Casque", "Plastron", "Bouclier"],
    "Outil": ["Épée", "Hache", "Pioche"],
    "Ornement": ["Amulette", "Totem"],
    "Ressource": ["Bois", "Métal"],
    "Projectile": ["Flèches"],
}

# enchantements proposés selon le type sélectionné
ENCHANTEMENTS = {
    "Armure": ["Resistance Feu", "Resistance Explosion", "Resistance Foudre"],
    "Outil": ["Bout Enflammé", "Foudre"],
}

# raretés disponibles
RARETES = ["commun", "rare", "epique", "legendary"]

# Remplissage par défaut (démo)
def remplir_objets_defaut():
    items = [
        ("casque", 1, "Inventaire"),
        ("plastron", 1, "Inventaire"),
        ("epee", 1, "Inventaire"),
        ("hache", 1, "Inventaire"),
        ("amulette", 1, "Inventaire"),
        ("bois", 50, "Inventaire"),
        ("metal", 30, "Inventaire"),
        ("fleches", 100, "Inventaire"),
        ("bouclier", 1, "Coffre"),
        ("pioche", 1, "Coffre"),
        ("totem", 1, "Coffre"),
    ]
    for modele, q, emplacement in items:
        obj = fab.creer_par_modele(modele, q)
        cont = gi.obtenir_conteneur(emplacement)
        if cont is None:
            cont = gi.creer_conteneur(emplacement)
        cont.ajouter(obj, obj.quantite)
    # sauvegarde initiale (silencieuse)
    try:
        gi.sauvegarder("Inventaire")
        gi.sauvegarder("Coffre")
    except Exception:
        pass

remplir_objets_defaut()

# -----------------------------
# Utilitaires métier / UI
# -----------------------------
def obtenir_conteneur_selectionne() -> str:
    return cont_var.get()

def sauvegarde_auto(nom_conteneur: str):
    """Sauvegarde automatique du conteneur passé (silencieuse)."""
    try:
        gi.sauvegarder(nom_conteneur)
    except Exception as e:
        # on affiche juste un avertissement non bloquant si la sauvegarde échoue (log console)
        print("Sauvegarde automatique impossible :", e)

def rafraichir_tableau():
    """Rafraîchit le Treeview sans toucher à la sélection si possible."""
    # mémoriser sélection
    sel = None
    try:
        sel = tree.selection()[0]
    except Exception:
        sel = None

    # vider et remplir
    for it in tree.get_children():
        tree.delete(it)
    cont = gi.obtenir_conteneur(obtenir_conteneur_selectionne())
    if cont is None:
        return
    for o in cont.get_tous():
        meta_str = str(getattr(o, "meta", ""))
        rarete = getattr(o, "rarete", "")
        classe = o.__class__.__name__
        tree.insert("", "end", iid=o.id, values=(o.nom, o.quantite, classe, rarete, meta_str))

    # restaurer sélection si possible
    if sel and tree.exists(sel):
        tree.selection_set(sel)

def maj_soustypes():
    t = type_var.get()
    list_s = SOUSTYPES.get(t, [])
    sous_combo['values'] = list_s
    if list_s:
        sous_combo.set(list_s[0])
    else:
        sous_combo.set("")

def maj_enchantements():
    t = type_var.get()
    opts = ENCHANTEMENTS.get(t, [])
    if opts:
        enchant_combo['values'] = opts
        enchant_combo.set(opts[0])
        enchant_combo.configure(state="readonly")
    else:
        enchant_combo.set("")
        enchant_combo.configure(state="disabled")

def appliquer_ajout():
    """Ajoute un objet via la fabrique en utilisant type/sous/quantité/rareté choisis."""
    sous = sous_type_var.get()
    if not sous:
        messagebox.showwarning("Erreur", "Choisis un sous-type avant d'ajouter.")
        return
    modele = MODELE_MAP.get(sous)
    if modele is None:
        messagebox.showerror("Erreur", "Modèle non connu.")
        return
    try:
        q = int(entry_qte.get())
        if q <= 0:
            raise ValueError
    except Exception:
        messagebox.showerror("Quantité invalide", "Indique une quantité entière positive.")
        return
    rarete = rarete_var.get() or "commun"
    nom_conteneur = obtenir_conteneur_selectionne()
    cont = gi.obtenir_conteneur(nom_conteneur)
    if cont is None:
        cont = gi.creer_conteneur(nom_conteneur)
    # on crée via la fabrique puis on ajuste la rareté dans meta si nécessaire
    obj = fab.creer_par_modele(modele, q)
    # forcer la rareté demandée
    if hasattr(obj, "rarete"):
        obj.rarete = rarete
    else:
        obj.meta["rarete"] = rarete
    cont.ajouter(obj, obj.quantite)
    rafraichir_tableau()
    sauvegarde_auto(nom_conteneur)

def appliquer_retrait():
    sel = tree.selection()
    if not sel:
        messagebox.showinfo("Aucune sélection", "Sélectionne un objet dans le tableau.")
        return
    objet_id = sel[0]
    try:
        q = int(entry_qte.get())
        if q <= 0:
            raise ValueError
    except Exception:
        messagebox.showerror("Quantité invalide", "Indique une quantité entière positive.")
        return
    nom_conteneur = obtenir_conteneur_selectionne()
    ok = gi.retirer_objet(nom_conteneur, objet_id, q)
    if not ok:
        messagebox.showerror("Erreur", "Impossible de retirer (vérifie la quantité).")
    rafraichir_tableau()
    sauvegarde_auto(nom_conteneur)

# -----------------------------
# (fonction de transfert supprimée)
# -----------------------------

# -----------------------------
# Panneau décoration (sélection requise)
# -----------------------------
def maj_panneau_decoration(event=None):
    """Met à jour l'état du panneau décoration selon la sélection dans le tableau."""
    sel = tree.selection()
    if not sel:
        label_deco_info.config(text="Sélectionne d'abord un objet dans le tableau.")
        btn_appliquer_deco.configure(state="disabled")
        # synchroniser enchantements pour le type courant
        maj_enchantements()
        return
    objet_id = sel[0]
    cont = gi.obtenir_conteneur(obtenir_conteneur_selectionne())
    if cont is None:
        label_deco_info.config(text="Conteneur introuvable.")
        btn_appliquer_deco.configure(state="disabled")
        return
    o = cont.objets.get(objet_id)
    if o is None:
        label_deco_info.config(text="Objet introuvable.")
        btn_appliquer_deco.configure(state="disabled")
        return
    # afficher info objet et activer déco si le type courant le permet
    label_deco_info.config(text=f"Objet sélectionné : {o.nom} ({o.__class__.__name__})")
    # activer/désactiver en fonction du type sélectionné
    t = type_var.get()
    if t in ENCHANTEMENTS:
        btn_appliquer_deco.configure(state="normal")
    else:
        btn_appliquer_deco.configure(state="disabled")

def appliquer_decoration():
    """Applique l'enchantement choisi sur l'objet sélectionné."""
    sel = tree.selection()
    if not sel:
        messagebox.showinfo("Aucune sélection", "Sélectionne un objet dans le tableau.")
        return
    objet_id = sel[0]
    cont = gi.obtenir_conteneur(obtenir_conteneur_selectionne())
    if cont is None:
        messagebox.showerror("Erreur", "Conteneur introuvable.")
        return
    o = cont.objets.get(objet_id)
    if o is None:
        messagebox.showerror("Erreur", "Objet introuvable.")
        return
    enchant = enchant_var.get()
    if not enchant:
        messagebox.showerror("Erreur", "Choisis un enchantement.")
        return
    try:
        valeur = int(entry_qte.get())
        if valeur <= 0:
            raise ValueError
    except Exception:
        messagebox.showerror("Valeur invalide", "Indique un entier positif dans Quantité pour la valeur de l'enchantement.")
        return
    t = type_var.get()
    # Appliquer selon la logique demandée :
    if t == "Armure":
        # transformations des noms d'enchantement en type + valeur
        # ex: "Resistance Feu" -> type_res="feu"
        if enchant.lower().startswith("resistance"):
            parts = enchant.split()
            type_res = parts[-1].lower()
        else:
            type_res = enchant.lower()
        cont.objets[objet_id] = EnchantementResistance(o, type_res, valeur)
    elif t == "Outil":
        # "Bout Enflammé" ou "Foudre" => bonus dégâts (on stocke le nom en meta et applique degats)
        cont.objets[objet_id] = EnchantementDegats(o, valeur)
        # ajouter meta explicite pour savoir quel enchantement (nom) a été appliqué
        cont.objets[objet_id].meta.setdefault("enchantements", []).append({"nom": enchant, "valeur": valeur})
    else:
        messagebox.showinfo("Non supporté", "Ce type d'objet ne supporte pas d'enchantement.")
        return
    rafraichir_tableau()
    sauvegarde_auto(obtenir_conteneur_selectionne())

# -----------------------------
# Construction interface
# -----------------------------
root = tk.Tk()
root.title("Gestion d'Inventaire - Sauvegarde Auto & Décoration")

# Top frame : conteneur / type / sous-type / rareté / quantité / ajout
frm_top = ttk.Frame(root, padding=8)
frm_top.pack(fill=tk.X)

ttk.Label(frm_top, text="Conteneur").grid(column=0, row=0, sticky=tk.W)
cont_var = tk.StringVar(value="Inventaire")
cont_combo = ttk.Combobox(frm_top, textvariable=cont_var, values=["Inventaire", "Coffre"], state="readonly", width=14)
cont_combo.grid(column=1, row=0, padx=6)
cont_combo.bind("<<ComboboxSelected>>", lambda e: rafraichir_tableau())

ttk.Label(frm_top, text="Type").grid(column=2, row=0, sticky=tk.W, padx=(12,0))
type_var = tk.StringVar(value="Armure")
type_combo = ttk.Combobox(frm_top, textvariable=type_var, values=list(SOUSTYPES.keys()), state="readonly", width=14)
type_combo.grid(column=3, row=0, padx=6)
type_combo.bind("<<ComboboxSelected>>", lambda e: (maj_soustypes(), maj_enchantements()))

ttk.Label(frm_top, text="Sous-type").grid(column=4, row=0, sticky=tk.W, padx=(12,0))
sous_type_var = tk.StringVar()
sous_combo = ttk.Combobox(frm_top, textvariable=sous_type_var, values=[], state="readonly", width=14)
sous_combo.grid(column=5, row=0, padx=6)

ttk.Label(frm_top, text="Rareté").grid(column=6, row=0, sticky=tk.W, padx=(12,0))
rarete_var = tk.StringVar(value="commun")
rarete_combo = ttk.Combobox(frm_top, textvariable=rarete_var, values=RARETES, state="readonly", width=12)
rarete_combo.grid(column=7, row=0, padx=6)

ttk.Label(frm_top, text="Quantité / Valeur").grid(column=0, row=1, sticky=tk.W, pady=(8,0))
entry_qte = ttk.Entry(frm_top, width=8)
entry_qte.insert(0, "1")
entry_qte.grid(column=1, row=1, sticky=tk.W, pady=(8,0))

btn_ajouter = ttk.Button(frm_top, text="Ajouter", command=appliquer_ajout)
btn_ajouter.grid(column=3, row=1, padx=6, pady=(8,0), sticky=tk.W)
btn_retirer = ttk.Button(frm_top, text="Retirer", command=appliquer_retrait)
btn_retirer.grid(column=4, row=1, padx=6, pady=(8,0), sticky=tk.W)
# bouton transfert retiré comme demandé

# Middle frame : Treeview
frm_mid = ttk.Frame(root, padding=8)
frm_mid.pack(fill=tk.BOTH, expand=True)

cols = ("nom", "quantite", "classe", "rarete", "meta")
tree = ttk.Treeview(frm_mid, columns=cols, show="headings", selectmode="browse")
tree.heading("nom", text="Nom")
tree.heading("quantite", text="Quantité")
tree.heading("classe", text="Classe")
tree.heading("rarete", text="Rareté")
tree.heading("meta", text="Meta")
tree.column("nom", width=220)
tree.column("quantite", width=80, anchor=tk.CENTER)
tree.column("classe", width=120, anchor=tk.CENTER)
tree.column("rarete", width=100, anchor=tk.CENTER)
tree.column("meta", width=320)
tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

scroll = ttk.Scrollbar(frm_mid, orient=tk.VERTICAL, command=tree.yview)
tree.configure(yscrollcommand=scroll.set)
scroll.pack(side=tk.RIGHT, fill=tk.Y)

# Right frame : panneau décoration (sélection requise)
frm_right = ttk.Frame(root, padding=8)
frm_right.pack(fill=tk.Y, side=tk.RIGHT)

ttk.Label(frm_right, text="Panneau Décoration", font=("Segoe UI", 10, "bold")).pack(anchor=tk.W, pady=(0,6))
label_deco_info = ttk.Label(frm_right, text="Sélectionne un objet dans le tableau.")
label_deco_info.pack(anchor=tk.W, pady=(0,8))

ttk.Label(frm_right, text="Enchantement").pack(anchor=tk.W)
enchant_var = tk.StringVar()
enchant_combo = ttk.Combobox(frm_right, textvariable=enchant_var, values=[], state="disabled", width=20)
enchant_combo.pack(anchor=tk.W, pady=4)

# le combobox d'enchantement est synchronisé avec la combobox principale via maj_enchantements()
enchant_combo.configure(state="disabled")  # initialement désactivé

ttk.Label(frm_right, text="Valeur (entier)").pack(anchor=tk.W, pady=(8,0))
entry_deco_val = ttk.Entry(frm_right, width=10)
entry_deco_val.insert(0, "1")
entry_deco_val.pack(anchor=tk.W, pady=4)

btn_appliquer_deco = ttk.Button(frm_right, text="Appliquer décoration", command=appliquer_decoration)
btn_appliquer_deco.pack(anchor=tk.W, pady=8)
btn_appliquer_deco.configure(state="disabled")

# sauvegarde rapide (bouton en bas droit)
ttk.Button(frm_right, text="Sauvegarder visible", command=lambda: (sauvegarde_auto(obtenir_conteneur_selectionne()), messagebox.showinfo("Sauvegarde", "Enregistré."))).pack(anchor=tk.W, pady=(20,4))
# bouton 'Charger' retiré pour éviter erreurs (sauvegarde auto gère tout)

# liaisons et initialisation UI
# synchroniser le combobox d'enchantement du panneau droit avec la sélection de type
def sync_enchant_combo():
    # remplit le combobox du panneau droit selon le type sélectionné
    t = type_var.get()
    opts = ENCHANTEMENTS.get(t, [])
    enchant_combo['values'] = opts
    if opts:
        enchant_combo.set(opts[0])
        enchant_combo.configure(state="readonly")
    else:
        enchant_combo.set("")
        enchant_combo.configure(state="disabled")
    # aussi synchroniser l'autre combobox de la ligne top si tu veux
    maj_enchantements()

# bind pour changements
type_combo.bind("<<ComboboxSelected>>", lambda e: (maj_soustypes(), sync_enchant_combo()))
sous_combo.bind("<<ComboboxSelected>>", lambda e: None)
cont_combo.bind("<<ComboboxSelected>>", lambda e: rafraichir_tableau())
# IMPORTANT : on n'appelle plus rafraichir_tableau() sur la sélection, sinon on perd la sélection
tree.bind("<<TreeviewSelect>>", lambda e: maj_panneau_decoration(e))
# rendre le panneau droit utilisable : attacher enchant_combo à enchant_var pour la fonction applique
enchant_combo.configure(textvariable=enchant_var)

# initialisation
maj_soustypes()
sync_enchant_combo()
rafraichir_tableau()

root.mainloop()
