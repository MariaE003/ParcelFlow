from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import NotFoundException
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import PublicColisStatusResponse
from app.modules.historique_livraison.repository import HistoriqueRepository

router = APIRouter(
    prefix="/public",
    tags=["Public"],
)


@router.get("/colis/{colis_id}/statut", response_model=PublicColisStatusResponse)
def get_public_colis_status(
    colis_id: int,
    db: Session = Depends(get_db),
):
    colis_repo = ColisRepository(db)
    historique_repo = HistoriqueRepository(db)

    colis = colis_repo.get_by_id(colis_id)
    if colis is None:
        raise NotFoundException("Colis introuvable")

    latest_historique = historique_repo.get_latest_by_colis_id(colis_id)
    last_update = (
        latest_historique.date_changement
        if latest_historique is not None
        else colis.date_creation
    )

    return PublicColisStatusResponse(
        id=colis.id,
        statut=colis.statut,
        ville_destination=colis.ville_destination,
        derniere_mise_a_jour=last_update,
    )