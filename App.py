# App.py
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

# s'assurer que les conteneurs de base existent
gi.creer_conteneur("Inventaire")
gi.creer_conteneur("Coffre")

# mapping lisible -> modèle (pour la fabrique)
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
# inverse utile
MODEL_TO_HUMAN = {v: k for k, v in MODELE_MAP.items()}

SOUSTYPES = {
    "Armure": ["Casque", "Plastron", "Bouclier"],
    "Outil": ["Épée", "Hache", "Pioche"],
    "Ornement": ["Amulette", "Totem"],
    "Ressource": ["Bois", "Métal"],
    "Projectile": ["Flèches"],
}

ENCHANTEMENTS = {
    "Armure": ["Resistance Feu", "Resistance Explosion", "Resistance Foudre"],
    "Outil": ["Bout Enflammé", "Foudre"],
}

RARETES = ["commun", "rare", "epique", "legendary"]

# Initialisation avec chargement depuis Stockage.json ou remplissage par défaut
from Infrastructure.Stockage_json import StockageJSON
stockage = StockageJSON("Stockage.json")

def initialiser_donnees():
    """Charge les données depuis Stockage.json ou crée les données par défaut."""
    gi.charger_tout()
    inv = gi.obtenir_conteneur("Inventaire")
    if inv is None or len(inv.get_tous()) == 0:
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
            cont = gi.obtenir_conteneur(emplacement) or gi.creer_conteneur(emplacement)
            cont.ajouter(obj, obj.quantite)
        gi.sauvegarder_tout()

initialiser_donnees()

# -----------------------------
# Utilitaires conteneurs / sauvegarde
# -----------------------------
def get_container_names():
    """Retourne la liste des conteneurs gérés par gi (essaye plusieurs attributs possibles)."""
    try:
        if hasattr(gi, "lister_conteneurs"):
            return gi.lister_conteneurs()
        if hasattr(gi, "conteneurs"):
            keys = list(gi.conteneurs.keys())
            if keys:
                return keys
        # do not reference a private attribute that may not exist; rely on
        # public API `lister_conteneurs` or `conteneurs` attribute instead.
    except Exception:
        pass
    # fallback
    return ["Inventaire", "Coffre"]

def obtenir_conteneur_selectionne() -> str:
    return cont_var.get()

def sauvegarde_auto(nom_conteneur: str = ""):
    """Sauvegarde en temps réel dans Stockage.json."""
    try:
        gi.sauvegarder_tout()
    except Exception as e:
        # log console si erreur, mais on n'interrompt pas l'utilisateur
        print("Sauvegarde automatique impossible :", e)

# -----------------------------
# UI : construction (layout + styles simples)
# -----------------------------
root = tk.Tk()
root.title("Gestion d'Inventaire — Projet")
root.geometry("1200x720")

style = ttk.Style()
style.theme_use("clam")
style.configure("TFrame", padding=6, background="#f6f8fa")
style.configure("Header.TLabel", font=("Segoe UI", 14, "bold"), background="#f6f8fa", foreground="#0b3d91")
style.configure("Normal.TLabel", font=("Segoe UI", 10), background="#f6f8fa", foreground="#22333b")
style.configure("TButton", background="#e1eef8", foreground="#0b3d91")
style.configure("Treeview", background="white", fieldbackground="white", foreground="#111")
style.configure("Treeview.Heading", background="#dbeafc", foreground="#0b3d91")
# éviter toute animation/variation de couleur au survol des en-têtes
style.map("Treeview.Heading", background=[]) 

# top status
top = ttk.Frame(root)
top.pack(fill=tk.X)
title = ttk.Label(top, text="Gestion d'Inventaire", style="Header.TLabel")
title.pack(side=tk.LEFT, padx=8, pady=8)
status_var = tk.StringVar(value="")

main = ttk.Frame(root)
main.pack(fill=tk.BOTH, expand=True, padx=8, pady=4)

left_col = ttk.Frame(main, width=260)
left_col.pack(side=tk.LEFT, fill=tk.Y, padx=(0,8))

mid_col = ttk.Frame(main)
mid_col.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

right_col = ttk.Frame(main, width=320)
right_col.pack(side=tk.RIGHT, fill=tk.Y, padx=(8,0))
# keep the right column width fixed so its contents are always visible
right_col.pack_propagate(False)

# --- Left: conteneur + filtres ---
card_containers = ttk.Frame(left_col)
card_containers.pack(fill=tk.X, pady=(0,8))

ttk.Label(card_containers, text="Conteneur", style="Normal.TLabel").pack(anchor=tk.W)
cont_var = tk.StringVar(value="Inventaire")
cont_combo = ttk.Combobox(card_containers, textvariable=cont_var, values=get_container_names(), state="readonly", width=20)
cont_combo.pack(anchor=tk.W, pady=6)
cont_combo.bind("<<ComboboxSelected>>", lambda e: rafraichir_tableau())

btn_new_container = ttk.Button(card_containers, text="Nouveau")
btn_new_container.pack(fill=tk.X, pady=(4,4))
btn_del_container = ttk.Button(card_containers, text="Supprimer")
btn_del_container.pack(fill=tk.X)

card_filters = ttk.Frame(left_col)
card_filters.pack(fill=tk.X, pady=(12,0))

ttk.Label(card_filters, text="Type", style="Normal.TLabel").pack(anchor=tk.W)
type_var = tk.StringVar(value="Armure")
type_combo = ttk.Combobox(card_filters, textvariable=type_var, values=list(SOUSTYPES.keys()), state="readonly", width=20)
type_combo.pack(anchor=tk.W, pady=(6,0))

ttk.Label(card_filters, text="Sous-type", style="Normal.TLabel").pack(anchor=tk.W, pady=(8,0))
sous_type_var = tk.StringVar()
sous_combo = ttk.Combobox(card_filters, textvariable=sous_type_var, values=[], state="readonly", width=20)
sous_combo.pack(anchor=tk.W, pady=(6,0))

ttk.Label(card_filters, text="Rareté", style="Normal.TLabel").pack(anchor=tk.W, pady=(8,0))
rarete_var = tk.StringVar(value="commun")
rarete_combo = ttk.Combobox(card_filters, textvariable=rarete_var, values=RARETES, state="readonly", width=20)
rarete_combo.pack(anchor=tk.W, pady=(6,0))

ttk.Label(card_filters, text="Quantité / Valeur", style="Normal.TLabel").pack(anchor=tk.W, pady=(8,0))
entry_qte = ttk.Entry(card_filters, width=12)
entry_qte.insert(0, "1")
entry_qte.pack(anchor=tk.W, pady=(6,0))

btn_add = ttk.Button(card_filters, text="Ajouter")
btn_add.pack(fill=tk.X, pady=(12,6))
btn_remove = ttk.Button(card_filters, text="Retirer")
btn_remove.pack(fill=tk.X)

# --- Middle: tableau (Treeview) ---
tree_card = ttk.Frame(mid_col)
tree_card.pack(fill=tk.BOTH, expand=True)

tv_label = ttk.Label(tree_card, text="Inventaire", style="Normal.TLabel")
tv_label.pack(anchor=tk.W)

cols = ("nom", "quantite", "classe", "rarete", "meta")
tree = ttk.Treeview(tree_card, columns=cols, show="headings", selectmode="browse")
for c in cols:
    tree.heading(c, text=c.capitalize())
# shrink columns slightly so the right panel is not pushed off-screen
tree.column("nom", width=260, anchor=tk.W)
tree.column("quantite", width=80, anchor=tk.CENTER)
tree.column("classe", width=100, anchor=tk.CENTER)
tree.column("rarete", width=100, anchor=tk.CENTER)
tree.column("meta", width=220, anchor=tk.W)
tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

scroll = ttk.Scrollbar(tree_card, orient=tk.VERTICAL, command=tree.yview)
tree.configure(yscrollcommand=scroll.set)
scroll.pack(side=tk.RIGHT, fill=tk.Y)

card_actions = ttk.Frame(mid_col)
card_actions.pack(fill=tk.X, pady=(12,0))

# --- Right: panneau décoration ---
card_deco = ttk.Frame(right_col)
card_deco.pack(fill=tk.Y)

ttk.Label(card_deco, text="Panneau Décoration", style="Header.TLabel").pack(anchor=tk.W, pady=(0,8))
label_deco_info = ttk.Label(card_deco, text="Sélectionne un objet dans le tableau.", style="Normal.TLabel")
label_deco_info.pack(anchor=tk.W, pady=(0,8))
label_deco_info.configure(wraplength=280)

ttk.Label(card_deco, text="Enchantement", style="Normal.TLabel").pack(anchor=tk.W)
enchant_var = tk.StringVar()
enchant_combo = ttk.Combobox(card_deco, textvariable=enchant_var, values=[], state="disabled", width=20)
enchant_combo.pack(anchor=tk.W, pady=(6,0), fill=tk.X)

ttk.Label(card_deco, text="Valeur (entier)", style="Normal.TLabel").pack(anchor=tk.W, pady=(8,0))
entry_deco_val = ttk.Entry(card_deco, width=12)
entry_deco_val.insert(0, "1")
entry_deco_val.pack(anchor=tk.W, pady=(6,0), fill=tk.X)

btn_appliquer_deco = ttk.Button(card_deco, text="Appliquer décoration")
btn_appliquer_deco.pack(anchor=tk.W, pady=(12,0))
btn_appliquer_deco.configure(state="disabled")
btn_appliquer_deco.pack_configure(fill=tk.X)

# -----------------------------
# Fonctions UI / Métier
# -----------------------------
def rafraichir_conteneurs():
    names = get_container_names()
    try:
        cont_combo['values'] = names
        if cont_var.get() not in names and names:
            cont_var.set(names[0])
    except Exception:
        pass

def rafraichir_tableau():
    # mémoriser sélection
    sel = None
    try:
        sel = tree.selection()[0]
    except Exception:
        sel = None

    # vider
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
    # mettre à jour panneau décoration selon sélection
    maj_panneau_decoration()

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
    cont = gi.obtenir_conteneur(nom_conteneur) or gi.creer_conteneur(nom_conteneur)
    obj = fab.creer_par_modele(modele, q)
    if hasattr(obj, "rarete"):
        obj.rarete = rarete
    else:
        obj.meta["rarete"] = rarete
    cont.ajouter(obj, obj.quantite)
    rafraichir_tableau()
    sauvegarde_auto()
    status_var.set(f"Ajouté {q}x {obj.nom} dans {nom_conteneur}")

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
    sauvegarde_auto()
    status_var.set(f"Retiré {q} de l'objet {objet_id} dans {nom_conteneur}")

def determiner_type_objet(o):
    if o is None:
        return None
    m = getattr(o, "modele", None)
    if m:
        human = MODEL_TO_HUMAN.get(m)
        if human:
            for t, lst in SOUSTYPES.items():
                if human in lst:
                    return t
    nom = getattr(o, "nom", None)
    if nom:
        for t, lst in SOUSTYPES.items():
            if nom in lst:
                return t
    cls = o.__class__.__name__.lower()
    for human, modele in MODELE_MAP.items():
        if cls == modele:
            for t, lst in SOUSTYPES.items():
                if human in lst:
                    return t
    return None

def maj_panneau_decoration(event=None):
    sel = tree.selection()
    if not sel:
        label_deco_info.config(text="Sélectionne d'abord un objet dans le tableau.")
        btn_appliquer_deco.configure(state="disabled")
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
    label_deco_info.config(text=f"Objet : {o.nom} ({o.__class__.__name__})")
    detected_type = determiner_type_objet(o)
    if detected_type:
        opts = ENCHANTEMENTS.get(detected_type, [])
        enchant_combo['values'] = opts
        if opts:
            enchant_combo.set(opts[0])
            enchant_combo.configure(state="readonly")
            btn_appliquer_deco.configure(state="normal")
        else:
            enchant_combo.set("")
            enchant_combo.configure(state="disabled")
            btn_appliquer_deco.configure(state="disabled")
    else:
        enchant_combo.set("")
        enchant_combo.configure(state="disabled")
        btn_appliquer_deco.configure(state="disabled")

def appliquer_decoration():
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
        valeur = int(entry_deco_val.get())
        if valeur <= 0:
            raise ValueError
    except Exception:
        messagebox.showerror("Valeur invalide", "Indique un entier positif pour la valeur.")
        return
    detected_type = determiner_type_objet(o)
    if not detected_type:
        messagebox.showinfo("Non supporté", "Impossible de déterminer le type de l'objet.")
        return
    allowed = ENCHANTEMENTS.get(detected_type, [])
    if enchant not in allowed:
        messagebox.showerror("Incompatible", f"L'enchantement '{enchant}' n'est pas applicable à ce type d'objet ({detected_type}).")
        return
    if detected_type == "Armure":
        if enchant.lower().startswith("resistance"):
            parts = enchant.split()
            type_res = parts[-1].lower()
        else:
            type_res = enchant.lower()
        cont.objets[objet_id] = EnchantementResistance(o, type_res, valeur)
    elif detected_type == "Outil":
        cont.objets[objet_id] = EnchantementDegats(o, valeur)
        cont.objets[objet_id].meta.setdefault("enchantements", []).append({"nom": enchant, "valeur": valeur})
    else:
        messagebox.showinfo("Non supporté", "Ce type d'objet ne supporte pas d'enchantement.")
        return
    rafraichir_tableau()
    sauvegarde_auto()
    status_var.set(f"Appliqué {enchant} ({valeur}) sur {o.nom}")

def on_tree_double_click(event):
    sel = tree.selection()
    if not sel:
        return
    objet_id = sel[0]
    cont = gi.obtenir_conteneur(obtenir_conteneur_selectionne())
    if cont is None:
        return
    o = cont.objets.get(objet_id)
    if o is None:
        return
    messagebox.showinfo("Objet", f"Nom: {o.nom}\nQuantité: {o.quantite}\nClasse: {o.__class__.__name__}\nMeta: {getattr(o, 'meta', {})}")

# la fonctionnalité de "sauvegarder visible" a été retirée (sauvegarde automatique utilisée)

def creer_conteneur_prompt():
    def do_create():
        name = ent.get().strip()
        if not name:
            messagebox.showwarning("Nom manquant", "Indique un nom de conteneur.")
            return
        try:
            gi.creer_conteneur(name)
        except Exception as e:
            messagebox.showerror("Erreur", str(e))
            return
        rafraichir_conteneurs()
        top.destroy()
        status_var.set(f"Conteneur '{name}' créé")
    top = tk.Toplevel(root)
    top.title("Créer conteneur")
    top.geometry("320x120")
    ttk.Label(top, text="Nom du conteneur").pack(pady=(10,4))
    ent = ttk.Entry(top)
    ent.pack(pady=(0,8), padx=10, fill=tk.X)
    ttk.Button(top, text="Créer", command=do_create).pack(pady=(0,8))

def supprimer_conteneur_prompt():
    name = obtenir_conteneur_selectionne()
    if not name:
        messagebox.showwarning("Aucune sélection", "Sélectionne un conteneur.")
        return
    if messagebox.askyesno("Confirmer", f"Supprimer le conteneur '{name}' ?"):
        try:
            if hasattr(gi, "supprimer_conteneur"):
                gi.supprimer_conteneur(name)
            else:
                cont = gi.obtenir_conteneur(name)
                if cont and hasattr(gi, "conteneurs"):
                    del gi.conteneurs[name]
        except Exception as e:
            messagebox.showerror("Erreur", str(e))
            return
        rafraichir_conteneurs()
        status_var.set(f"Conteneur '{name}' supprimé")

# -----------------------------
# Bind widgets aux fonctions
# -----------------------------
btn_add.configure(command=appliquer_ajout)
btn_remove.configure(command=appliquer_retrait)
btn_appliquer_deco.configure(command=appliquer_decoration)
btn_new_container.configure(command=creer_conteneur_prompt)
btn_del_container.configure(command=supprimer_conteneur_prompt)

type_combo.bind("<<ComboboxSelected>>", lambda e: (maj_soustypes(), maj_enchantements(), sync_enchant_combo()))
sous_combo.bind("<<ComboboxSelected>>", lambda e: None)
cont_combo.bind("<<ComboboxSelected>>", lambda e: rafraichir_tableau())

def sync_enchant_combo():
    t = type_var.get()
    opts = ENCHANTEMENTS.get(t, [])
    enchant_combo['values'] = opts
    if opts:
        enchant_combo.set(opts[0])
        enchant_combo.configure(state="readonly")
    else:
        enchant_combo.set("")
        enchant_combo.configure(state="disabled")
    # keep maj_enchantements for other places that update UI
    maj_enchantements()

tree.bind("<<TreeviewSelect>>", lambda e: maj_panneau_decoration(e))
tree.bind("<Double-1>", on_tree_double_click)

# initialisation UI
maj_soustypes()
sync_enchant_combo()
rafraichir_conteneurs()
rafraichir_tableau()

root.mainloop()
