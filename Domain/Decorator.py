# Domain/decorator.py
# Decorator pattern : ajouter des propriétés (enchantements, promotions...)

from .Objet import Objet
from typing import Dict, Any

class ObjetDecorator(Objet):
    """Wrapper qui ajoute des propriétés à un Objet existant."""
    def __init__(self, objet: Objet, meta_supp: Dict[str, Any] | None = None):
        # on garde la même id/nom/rarete/quantite
        super().__init__(objet.id, objet.nom, objet.rarete, objet.quantite, dict(objet.meta))
        self._objet_origine = objet
        self.meta.update(meta_supp or {})

    def to_dict(self):
        d = self._objet_origine.to_dict()
        # fusionner meta
        merged_meta = dict(self._objet_origine.meta)
        merged_meta.update(self.meta)
        d["meta"] = merged_meta
        return d

# Exemples d'enchantements spécifiques
class EnchantementResistance(ObjetDecorator):
    def __init__(self, objet, type_resistance: str, valeur: int):
        ajout = {"resistances": {type_resistance: valeur}}
        # fusion si l'objet a déjà des resistances
        meta_supp = {}
        if "resistances" in objet.meta:
            meta_supp = dict(objet.meta)
            meta_supp["resistances"] = dict(objet.meta.get("resistances", {}))
            meta_supp["resistances"].update(ajout["resistances"])
        else:
            meta_supp = ajout
        super().__init__(objet, meta_supp)

class EnchantementDegats(ObjetDecorator):
    def __init__(self, objet, bonus_degats: int):
        meta_supp = {"degats_bonus": int(bonus_degats)}
        super().__init__(objet, meta_supp)
