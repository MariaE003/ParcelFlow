from app.core.exceptions import NotFoundException
from app.modules.zone.model import Zone
from app.modules.zone.repository import ZoneRepository
from app.modules.zone.schemas import ZoneCreate, ZoneUpdate


class ZoneService:

    def __init__(self, repository: ZoneRepository):
        self.repository = repository

    def create(self, data: ZoneCreate) -> Zone:
        zone = Zone(
            nom=data.nom,
            code_postal=data.code_postal,
        )

        try:
            created = self.repository.create(zone)
            self.repository.commit()
            self.repository.db.refresh(created)
            return created
        except Exception:
            self.repository.rollback()
            raise

    def get_by_id(self, zone_id: int) -> Zone:
        zone = self.repository.get_by_id(zone_id)
        if zone is None:
            raise NotFoundException("Zone introuvable")
        return zone

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        search: str | None = None,
        sort_by: str = "id",
        order: str = "asc",
    ) -> list[Zone]:
        return self.repository.get_all(
            skip=skip,
            limit=limit,
            search=search,
            sort_by=sort_by,
            order=order,
        )

    def update(self, zone_id: int, data: ZoneUpdate) -> Zone:
        zone = self.get_by_id(zone_id)
        update_data = data.model_dump(exclude_unset=True, exclude_none=True)

        for key, value in update_data.items():
            setattr(zone, key, value)

        try:
            updated = self.repository.update(zone)
            self.repository.commit()
            self.repository.db.refresh(updated)
            return updated
        except Exception:
            self.repository.rollback()
            raise

    def delete(self, zone_id: int) -> None:
        zone = self.get_by_id(zone_id)

        try:
            self.repository.delete(zone)
            self.repository.commit()
        except Exception:
            self.repository.rollback()
            raise