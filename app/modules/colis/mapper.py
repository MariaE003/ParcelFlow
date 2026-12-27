from app.modules.colis.model import Colis
from app.modules.colis.schemas import ColisResponse


def to_response(colis: Colis) -> ColisResponse:
    return ColisResponse.model_validate(colis)