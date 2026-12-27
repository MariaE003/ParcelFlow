from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.destinataire.model import Destinataire


class DestinataireRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, destinataire: Destinataire) -> Destinataire:
        self.db.add(destinataire)
        self.db.flush()
        return destinataire

    def get_all(self, skip: int = 0, limit: int = 100) -> list[Destinataire]:
        statement = select(Destinataire).offset(skip).limit(limit)
        return list(self.db.scalars(statement).all())

    def get_by_id(self, destinataire_id: int) -> Destinataire | None:
        return self.db.get(Destinataire, destinataire_id)

    def get_by_email(self, email: str) -> Destinataire | None:
        statement = select(Destinataire).where(Destinataire.email == email)
        return self.db.scalar(statement)

    def update(self, destinataire: Destinataire) -> Destinataire:
        self.db.flush()
        return destinataire

    def delete(self, destinataire: Destinataire) -> None:
        self.db.delete(destinataire)
        self.db.flush()

    def commit(self) -> None:
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()