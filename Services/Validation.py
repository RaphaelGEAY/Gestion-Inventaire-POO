# Services/validation.py
# Validation simple des opérations métier

def valider_quantite(quantite):
    try:
        q = int(quantite)
        if q < 0:
            raise ValueError("La quantité doit être >= 0")
        return q
    except Exception as e:
        raise ValueError(f"Quantité invalide : {e}")
