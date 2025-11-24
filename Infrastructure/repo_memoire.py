from Domain.interfaces import IInventaireRepository
from Domain.item_inventaire import ItemInventaire

class RepositoryMemoire(IInventaireRepository):
    def __init__(self):
        self._items = {}

    def _cle(self, pid: str, loc: str | None):
        return f"{pid}::{loc or 'default'}"

    def obtenir(self, produit_id, emplacement=None):
        return self._items.get(self._cle(produit_id, emplacement))

    def sauvegarder(self, item: ItemInventaire):
        self._items[self._cle(item.produit.id, item.emplacement)] = item

    def tout(self):
        return list(self._items.values())
