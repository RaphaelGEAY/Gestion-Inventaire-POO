from abc import ABC, abstractmethod
from typing import List, Optional
from .item_inventaire import ItemInventaire

class IInventaireRepository(ABC):
    @abstractmethod
    def obtenir(self, produit_id: str, emplacement: str | None = None) -> ItemInventaire | None:
        ...

    @abstractmethod
    def sauvegarder(self, item: ItemInventaire) -> None:
        ...

    @abstractmethod
    def tout(self) -> List[ItemInventaire]:
        ...

class IObservateur(ABC):
    @abstractmethod
    def notifier(self, evenement: str, donnees: dict):
        ...

class IAdapteurStockExterne(ABC):
    @abstractmethod
    def pousser_mise_a_jour(self, sku: str, quantite: int):
        ...
