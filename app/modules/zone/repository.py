from sqlalchemy import asc, desc, or_, select
from sqlalchemy.orm import Session

from app.modules.zone.model import Zone

SORTABLE_COLUMNS = {
    "id": Zone.id,
    "nom": Zone.nom,
    "code_postal": Zone.code_postal,
}


class ZoneRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, zone: Zone) -> Zone:
        self.db.add(zone)
        self.db.flush()
        return zone

    def get_by_id(self, zone_id: int) -> Zone | None:
        return self.db.get(Zone, zone_id)

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        search: str | None = None,
        sort_by: str = "id",
        order: str = "asc",
    ) -> list[Zone]:
        statement = select(Zone)

        if search:
            pattern = f"%{search}%"
            statement = statement.where(
                or_(
                    Zone.nom.ilike(pattern),
                    Zone.code_postal.ilike(pattern),
                )
            )

        column = SORTABLE_COLUMNS.get(sort_by, Zone.id)
        order_fn = desc if order.lower() == "desc" else asc
        statement = statement.order_by(order_fn(column)).offset(skip).limit(limit)

        return list(self.db.scalars(statement).all())

    def update(self, zone: Zone) -> Zone:
        self.db.flush()
        return zone

    def delete(self, zone: Zone) -> None:
        self.db.delete(zone)
        self.db.flush()

    def commit(self) -> None:
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()