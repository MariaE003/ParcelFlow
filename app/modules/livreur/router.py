from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.livreur.mapper import to_response
from app.modules.livreur.repository import LivreurRepository
from app.modules.livreur.schemas import LivreurCreate, LivreurResponse, LivreurUpdate
from app.modules.livreur.service import LivreurService

router = APIRouter(
    prefix="/livreurs",
    tags=["Livreurs"],
)


def get_livreur_service(db: Session = Depends(get_db)) -> LivreurService:
    repository = LivreurRepository(db)
    return LivreurService(repository)


@router.post("/", response_model=LivreurResponse, status_code=201)
def create_livreur(
    data: LivreurCreate,
    service: LivreurService = Depends(get_livreur_service),
):
    livreur = service.create_livreur(data)
    return to_response(livreur)


@router.get("/", response_model=list[LivreurResponse])
def get_all(
    skip: int = 0,
    limit: int = 100,
    search: str | None = None,
    id_zone: int | None = None,
    sort_by: str = Query(default="id"),
    order: str = Query(default="asc", pattern="^(asc|desc)$"),
    service: LivreurService = Depends(get_livreur_service),
):
    livreurs = service.get_all(
        skip=skip,
        limit=limit,
        search=search,
        id_zone=id_zone,
        sort_by=sort_by,
        order=order,
    )
    return [to_response(l) for l in livreurs]


@router.get("/{livreur_id}", response_model=LivreurResponse)
def get_by_id(
    livreur_id: int,
    service: LivreurService = Depends(get_livreur_service),
):
    livreur = service.get_by_id(livreur_id)
    return to_response(livreur)


@router.put("/{livreur_id}", response_model=LivreurResponse)
def update_livreur(
    livreur_id: int,
    data: LivreurUpdate,
    service: LivreurService = Depends(get_livreur_service),
):
    livreur = service.update_livreur(livreur_id, data)
    return to_response(livreur)


@router.delete("/{livreur_id}")
def delete_livreur(
    livreur_id: int,
    service: LivreurService = Depends(get_livreur_service),
):
    return service.delete_livreur(livreur_id)