from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.historique_livraison.mapper import to_response
from app.modules.historique_livraison.repository import HistoriqueRepository
from app.modules.historique_livraison.schemas import (
    HistoriqueCreate,
    HistoriqueResponse,
    HistoriqueUpdate,
)
from app.modules.historique_livraison.service import HistoriqueService

from app.modules.auth.dependencies import get_current_user, require_roles
from app.modules.auth.enums import UserRole
from app.modules.auth.model import Utilisateur

router = APIRouter(
    prefix="/historiques",
    tags=["Historique Livraison"],
)


def get_historique_service(db: Session = Depends(get_db)) -> HistoriqueService:
    repository = HistoriqueRepository(db)
    return HistoriqueService(repository)


@router.post("/", response_model=HistoriqueResponse, status_code=201)
def create_historique(
    data: HistoriqueCreate,
    current_user: Utilisateur = Depends(
        require_roles(UserRole.GESTIONNAIRE, UserRole.LIVREUR)
    ),
    service: HistoriqueService = Depends(get_historique_service),
):
    historique = service.create_historique(data)
    return to_response(historique)


@router.get("/", response_model=list[HistoriqueResponse])
def get_all(
    current_user: Utilisateur = Depends(get_current_user),
    service: HistoriqueService = Depends(get_historique_service),
):
    historiques = service.get_all()
    return [to_response(h) for h in historiques]


@router.get("/{historique_id}", response_model=HistoriqueResponse)
def get_by_id(
    historique_id: int,
    current_user: Utilisateur = Depends(get_current_user),
    service: HistoriqueService = Depends(get_historique_service),
):
    historique = service.get_by_id(historique_id)
    return to_response(historique)


@router.put("/{historique_id}", response_model=HistoriqueResponse)
def update(
    historique_id: int,
    data: HistoriqueUpdate,
    current_user: Utilisateur = Depends(
        require_roles(UserRole.GESTIONNAIRE, UserRole.LIVREUR)
    ),
    service: HistoriqueService = Depends(get_historique_service),
):
    historique = service.update(historique_id, data)
    return to_response(historique)


@router.delete("/{historique_id}")
def delete(
    historique_id: int,
    current_user: Utilisateur = Depends(require_roles(UserRole.GESTIONNAIRE)),
    service: HistoriqueService = Depends(get_historique_service),
):
    return service.delete(historique_id)