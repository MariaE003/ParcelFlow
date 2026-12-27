from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.dependencies import get_current_user, require_roles
from app.modules.auth.enums import UserRole
from app.modules.auth.model import Utilisateur
from app.modules.colis.mapper import to_response
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import ColisCreate, ColisResponse, ColisUpdate
from app.modules.colis.service import ColisService

router = APIRouter(
    prefix="/colis",
    tags=["Colis"],
)


def get_colis_service(db: Session = Depends(get_db)) -> ColisService:
    repository = ColisRepository(db)
    return ColisService(repository)


@router.post("/", response_model=ColisResponse, status_code=201)
def create_colis(
    data: ColisCreate,
    current_user: Utilisateur = Depends(
        require_roles(UserRole.GESTIONNAIRE, UserRole.CLIENT_EXPEDITEUR)
    ),
    service: ColisService = Depends(get_colis_service),
):
    colis = service.create_colis(data, current_user=current_user)
    return to_response(colis)


@router.get("/", response_model=list[ColisResponse])
def get_all_colis(
    skip: int = 0,
    limit: int = 100,
    statut: str | None = None,
    priorite: str | None = None,
    id_zone: int | None = None,
    ville_destination: str | None = None,
    search: str | None = None,
    sort_by: str = Query(default="date_creation"),
    order: str = Query(default="desc", pattern="^(asc|desc)$"),
    current_user: Utilisateur = Depends(get_current_user),
    service: ColisService = Depends(get_colis_service),
):
    colis_list = service.get_all_colis(
        skip=skip,
        limit=limit,
        statut=statut,
        priorite=priorite,
        id_zone=id_zone,
        ville_destination=ville_destination,
        search=search,
        sort_by=sort_by,
        order=order,
        current_user=current_user,
    )
    return [to_response(c) for c in colis_list]


@router.get("/{colis_id}", response_model=ColisResponse)
def get_colis(
    colis_id: int,
    current_user: Utilisateur = Depends(get_current_user),
    service: ColisService = Depends(get_colis_service),
):
    colis = service.get_colis(colis_id, current_user=current_user)
    return to_response(colis)


@router.put("/{colis_id}", response_model=ColisResponse)
def update_colis(
    colis_id: int,
    data: ColisUpdate,
    current_user: Utilisateur = Depends(
        require_roles(UserRole.GESTIONNAIRE, UserRole.LIVREUR)
    ),
    service: ColisService = Depends(get_colis_service),
):
    colis = service.update_colis(colis_id, data, current_user=current_user)
    return to_response(colis)


@router.delete("/{colis_id}")
def delete_colis(
    colis_id: int,
    current_user: Utilisateur = Depends(require_roles(UserRole.GESTIONNAIRE)),
    service: ColisService = Depends(get_colis_service),
):
    return service.delete_colis(colis_id)