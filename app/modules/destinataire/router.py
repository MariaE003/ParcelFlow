from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.destinataire.mapper import to_response
from app.modules.destinataire.repository import DestinataireRepository
from app.modules.destinataire.schemas import (
    DestinataireCreate,
    DestinataireResponse,
    DestinataireUpdate,
)
from app.modules.destinataire.service import DestinataireService

router = APIRouter(
    prefix="/destinataires",
    tags=["Destinataires"],
)


def get_destinataire_service(db: Session = Depends(get_db)) -> DestinataireService:
    repository = DestinataireRepository(db)
    return DestinataireService(repository)


@router.post("/", response_model=DestinataireResponse, status_code=201)
def create_destinataire(
    data: DestinataireCreate,
    service: DestinataireService = Depends(get_destinataire_service),
):
    destinataire = service.create_destinataire(data)
    return to_response(destinataire)


@router.get("/", response_model=list[DestinataireResponse])
def get_all(
    skip: int = 0,
    limit: int = 100,
    service: DestinataireService = Depends(get_destinataire_service),
):
    destinataires = service.get_all(skip, limit)
    return [to_response(d) for d in destinataires]


@router.get("/{destinataire_id}", response_model=DestinataireResponse)
def get_by_id(
    destinataire_id: int,
    service: DestinataireService = Depends(get_destinataire_service),
):
    destinataire = service.get_by_id(destinataire_id)
    return to_response(destinataire)


@router.put("/{destinataire_id}", response_model=DestinataireResponse)
def update_destinataire(
    destinataire_id: int,
    data: DestinataireUpdate,
    service: DestinataireService = Depends(get_destinataire_service),
):
    destinataire = service.update_destinataire(destinataire_id, data)
    return to_response(destinataire)


@router.delete("/{destinataire_id}")
def delete_destinataire(
    destinataire_id: int,
    service: DestinataireService = Depends(get_destinataire_service),
):
    return service.delete_destinataire(destinataire_id)