from Domain.item_inventaire import ItemInventaire

def ajouter_enchantement(item: ItemInventaire, nom: str, puissance: int):
    enchant = {"nom": nom, "puissance": puissance}
    item.proprietes.setdefault("enchants", []).append(enchant)
    return item
