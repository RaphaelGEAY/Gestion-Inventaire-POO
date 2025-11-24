from dataclasses import dataclass, field
from datetime import datetime
import uuid

@dataclass
class OperationStock:
    id: str
    produit_id: str
    delta: int
    raison: str
    timestamp: datetime = field(default_factory=datetime.utcnow)

    @staticmethod
    def creer(produit_id: str, delta: int, raison: str):
        return OperationStock(
            id=str(uuid.uuid4()),
            produit_id=produit_id,
            delta=delta,
            raison=raison
        )
