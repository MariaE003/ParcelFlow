from sqlalchemy import asc, desc, or_, select
from sqlalchemy.orm import Session

from app.modules.colis.model import Colis
from app.modules.historique_livraison.model import HistoriqueLivraison

SORTABLE_COLUMNS = {
    "id": Colis.id,
    "date_creation": Colis.date_creation,
    "poids": Colis.poids,
    "statut": Colis.statut,
    "priorite": Colis.priorite,
    "ville_destination": Colis.ville_destination,
}


class ColisRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, colis: Colis) -> Colis:
        self.db.add(colis)
        self.db.flush()
        return colis

    def add_historique(self, historique: HistoriqueLivraison) -> HistoriqueLivraison:
        self.db.add(historique)
        self.db.flush()
        return historique

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        statut: str | None = None,
        priorite: str | None = None,
        id_zone: int | None = None,
        ville_destination: str | None = None,
        search: str | None = None,
        sort_by: str = "date_creation",
        order: str = "desc",
    ) -> list[Colis]:
        statement = select(Colis)

        if statut:
            statement = statement.where(Colis.statut == statut)
        if priorite:
            statement = statement.where(Colis.priorite == priorite)
        if id_zone is not None:
            statement = statement.where(Colis.id_zone == id_zone)
        if ville_destination:
            statement = statement.where(Colis.ville_destination.ilike(f"%{ville_destination}%"))
        if search:
            pattern = f"%{search}%"
            statement = statement.where(
                or_(
                    Colis.description.ilike(pattern),
                    Colis.ville_destination.ilike(pattern),
                    Colis.statut.ilike(pattern),
                )
            )

        column = SORTABLE_COLUMNS.get(sort_by, Colis.date_creation)
        order_fn = desc if order.lower() == "desc" else asc
        statement = statement.order_by(order_fn(column)).offset(skip).limit(limit)

        return list(self.db.scalars(statement).all())

    def get_by_id(self, colis_id: int) -> Colis | None:
        return self.db.get(Colis, colis_id)

    def update(self, colis: Colis) -> Colis:
        self.db.flush()
        return colis

    def delete(self, colis: Colis) -> None:
        self.db.delete(colis)
        self.db.flush()

    def commit(self) -> None:
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()