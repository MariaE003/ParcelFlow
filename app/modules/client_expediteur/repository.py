from sqlalchemy import asc, desc, or_, select
from sqlalchemy.orm import Session

from app.modules.client_expediteur.model import ClientExpediteur

SORTABLE_COLUMNS = {
    "id": ClientExpediteur.id,
    "nom": ClientExpediteur.nom,
    "prenom": ClientExpediteur.prenom,
    "email": ClientExpediteur.email,
    "adresse": ClientExpediteur.adresse,
}


class ClientExpediteurRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, client: ClientExpediteur) -> ClientExpediteur:
        self.db.add(client)
        self.db.flush()
        return client

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        search: str | None = None,
        sort_by: str = "id",
        order: str = "asc",
    ) -> list[ClientExpediteur]:
        statement = select(ClientExpediteur)

        if search:
            pattern = f"%{search}%"
            statement = statement.where(
                or_(
                    ClientExpediteur.nom.ilike(pattern),
                    ClientExpediteur.prenom.ilike(pattern),
                    ClientExpediteur.email.ilike(pattern),
                    ClientExpediteur.telephone.ilike(pattern),
                    ClientExpediteur.adresse.ilike(pattern),
                )
            )

        column = SORTABLE_COLUMNS.get(sort_by, ClientExpediteur.id)
        order_fn = desc if order.lower() == "desc" else asc
        statement = statement.order_by(order_fn(column)).offset(skip).limit(limit)

        return list(self.db.scalars(statement).all())

    def get_by_id(self, client_id: int) -> ClientExpediteur | None:
        return self.db.get(ClientExpediteur, client_id)

    def get_by_email(self, email: str) -> ClientExpediteur | None:
        statement = select(ClientExpediteur).where(ClientExpediteur.email == email)
        return self.db.scalar(statement)

    def update(self, client: ClientExpediteur) -> ClientExpediteur:
        self.db.flush()
        return client

    def delete(self, client: ClientExpediteur) -> None:
        self.db.delete(client)
        self.db.flush()

    def commit(self) -> None:
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()