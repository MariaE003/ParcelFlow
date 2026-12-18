import model as Zone
from schemas import ZoneCreate, ZoneUpdate
from repositories.zone_repository import ZoneRepository
from mapper import to_zone_response


class ZoneService:

    def __init__(self, repository: ZoneRepository):
        self.repository = repository

    def create(self, data: ZoneCreate):
        zone = Zone(
            nom=data.nom,
            code_postal=data.code_postal
        )

        result = self.repository.create(zone)

        return to_zone_response(result)

    def get_by_id(self, zone_id: int):
        zone = self.repository.get_by_id(zone_id)

        if zone is None:
            raise ValueError("Zone introuvable")

        return to_zone_response(zone)

    def get_all(self, page=1, limit=10):
        if page < 1 or limit < 1:
            raise ValueError("Pagination invalide")

        skip = (page - 1) * limit
        zones = self.repository.get_all(skip, limit)

        return [to_zone_response(zone) for zone in zones]


    def delete(self, zone_id: int):
        zone = self.repository.get_by_id(zone_id)

        if zone is None:
            raise ValueError("Zone introuvable")

        self.repository.delete(zone)

        return "Zone supprimée avec succès"