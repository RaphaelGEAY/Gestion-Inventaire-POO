from Domain.produit import Produit

class FabriqueProduit:
    """Abstract Factory permettant de créer des produits selon contexte."""

    @staticmethod
    def produit_ecommerce(sku: str, nom: str, prix: float, categorie_id: str):
        return Produit.creer(
            sku, nom, {
                "prix": prix,
                "categorie_id": categorie_id
            }
        )

    @staticmethod
    def objet_jeu(sku: str, nom: str, rarete: str, niveau: int = 1):
        return Produit.creer(
            sku, nom, {
                "rarete": rarete,
                "niveau": niveau
            }
        )
