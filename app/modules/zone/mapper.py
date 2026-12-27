
from app.modules.zone.schemas import ZoneResponse


def to_zone_response(zone)->ZoneResponse:
    return ZoneResponse(
        id=zone.id,
        nom=zone.nom,
        code_postal=zone.code_postal,
    )