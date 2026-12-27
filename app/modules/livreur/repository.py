from sqlalchemy import asc, desc, or_, select
from sqlalchemy.orm import Session

from app.modules.livreur.model import Livreur

SORTABLE_COLUMNS = {
    "id": Livreur.id,
    "nom": Livreur.nom,
    "prenom": Livreur.prenom,
    "vehicule": Livreur.vehicule,
    "id_zone": Livreur.id_zone,
}


class LivreurRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, livreur: Livreur) -> Livreur:
        self.db.add(livreur)
        self.db.flush()
        return livreur

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        search: str | None = None,
        id_zone: int | None = None,
        sort_by: str = "id",
        order: str = "asc",
    ) -> list[Livreur]:
        statement = select(Livreur)

        if id_zone is not None:
            statement = statement.where(Livreur.id_zone == id_zone)

        if search:
            pattern = f"%{search}%"
            statement = statement.where(
                or_(
                    Livreur.nom.ilike(pattern),
                    Livreur.prenom.ilike(pattern),
                    Livreur.telephone.ilike(pattern),
                    Livreur.vehicule.ilike(pattern),
                )
            )

        column = SORTABLE_COLUMNS.get(sort_by, Livreur.id)
        order_fn = desc if order.lower() == "desc" else asc
        statement = statement.order_by(order_fn(column)).offset(skip).limit(limit)

        return list(self.db.scalars(statement).all())

    def get_by_id(self, livreur_id: int) -> Livreur | None:
        return self.db.get(Livreur, livreur_id)

    def get_by_telephone(self, telephone: str) -> Livreur | None:
        statement = select(Livreur).where(Livreur.telephone == telephone)
        return self.db.scalar(statement)

    def update(self, livreur: Livreur) -> Livreur:
        self.db.flush()
        return livreur

    def delete(self, livreur: Livreur) -> None:
        self.db.delete(livreur)
        self.db.flush()

    def commit(self) -> None:
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()