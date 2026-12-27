from sqlalchemy import select,desc
from sqlalchemy.orm import Session

from app.modules.historique_livraison.model import HistoriqueLivraison


class HistoriqueRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, historique: HistoriqueLivraison) -> HistoriqueLivraison:
        self.db.add(historique)
        self.db.flush()
        return historique

    def get_all(self) -> list[HistoriqueLivraison]:
        statement = select(HistoriqueLivraison)
        return list(self.db.scalars(statement).all())

    def get_by_id(self, historique_id: int) -> HistoriqueLivraison | None:
        return self.db.get(HistoriqueLivraison, historique_id)

    def update(self, historique: HistoriqueLivraison) -> HistoriqueLivraison:
        self.db.flush()
        return historique

    def delete(self, historique: HistoriqueLivraison) -> None:
        self.db.delete(historique)
        self.db.flush()

    def commit(self) -> None:
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()

    def get_latest_by_colis_id(self, colis_id: int) -> HistoriqueLivraison | None:
        statement = (
            select(HistoriqueLivraison)
            .where(HistoriqueLivraison.id_colis == colis_id)
            .order_by(
                desc(HistoriqueLivraison.date_changement),
                desc(HistoriqueLivraison.id)
            )
            .limit(1)
        )
        return self.db.scalars(statement).first()