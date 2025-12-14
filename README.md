# Gestionnaire d'Inventaire — Projet POO avancée

Projet réalisé par Raphaël GEAY, Hugo AGUER et Nicolas GALMICHE.

## Contexte et objectif
Ce projet a été réalisé dans le cours de POO avancée. Son objectif principal est d'appliquer et de maîtriser des concepts et patterns de conception orientée objet (notamment le pattern Factory et le pattern Decorator), en construisant une petite application graphique (Tkinter) servant à gérer un inventaire d'objets.

## Fonctionnalités principales
- Interface graphique légère basée sur Tkinter.
- Pattern Factory : création d'objets à partir de modèles/identifiants.
- Pattern Decorator : application d'enchantements (ajout de résistances, dégâts, etc.) sans modifier les classes existantes.
- Sauvegarde automatique en JSON : persistance de tous les conteneurs dans `Stockage.json`.
- Gestion multi-conteneurs (Inventaire, Coffre, et conteneurs personnalisés).

## Architecture du projet
- `App.py` : point d'entrée de l'application et UI Tkinter.
- `Domain/` : modèle métier — définitions d'objets (`Objet.py`), équipements (`Equipement.py`), ressources (`Ressource.py`), consommables (`Consommable.py`), décorateurs (`Decorator.py`) et la `Factory`.
- `Infrastructure/` : composants d'infrastructure (ex. `Stockage_json.py`) pour la persistance.
- `Services/` : logique applicative et utilitaires (ex. `Gestion_inventaire.py`, `Validation.py`).

## Exemples d'objets et sous-types
- Armure : Casque, Plastron, Bouclier
- Outil : Épée, Hache, Pioche
- Ornement : Amulette, Totem
- Consommable : Pomme, Potion
- Ressource : Bois, Métal
- Projectile : Flèches

## Lancer l'application
1) Assurez-vous d'utiliser Python 3.10+.

2) Lancer l'application :

```bash
python3 App.py
```

## Sauvegarde et chargement
L'application sauvegarde automatiquement tous les conteneurs et objets dans `Stockage.json` au fur et à mesure des opérations (ajouts, retraits, décorations). À l'ouverture, l'application charge les données depuis ce fichier si présent.
