from Domain.interfaces import IAdapteurStockExterne

class AdapteurFictif(IAdapteurStockExterne):
    def pousser_mise_a_jour(self, sku: str, quantite: int):
        print(f"[ADAPT] Mise à jour externe envoyée : {sku} -> {quantite}")
