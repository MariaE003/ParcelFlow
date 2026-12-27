from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.client_expediteur.mapper import to_response
from app.modules.client_expediteur.repository import ClientExpediteurRepository
from app.modules.client_expediteur.schemas import (
    ClientExpediteurCreate,
    ClientExpediteurResponse,
    ClientExpediteurUpdate,
)
from app.modules.client_expediteur.service import ClientExpediteurService

router = APIRouter(
    prefix="/clients-expediteurs",
    tags=["Clients Expediteurs"],
)


def get_client_service(db: Session = Depends(get_db)) -> ClientExpediteurService:
    repository = ClientExpediteurRepository(db)
    return ClientExpediteurService(repository)


@router.post("/", response_model=ClientExpediteurResponse, status_code=201)
def create_client(
    data: ClientExpediteurCreate,
    service: ClientExpediteurService = Depends(get_client_service),
):
    client = service.create_client(data)
    return to_response(client)


@router.get("/", response_model=list[ClientExpediteurResponse])
def get_all_clients(
    skip: int = 0,
    limit: int = 100,
    search: str | None = None,
    sort_by: str = Query(default="id"),
    order: str = Query(default="asc", pattern="^(asc|desc)$"),
    service: ClientExpediteurService = Depends(get_client_service),
):
    clients = service.get_all_clients(
        skip=skip,
        limit=limit,
        search=search,
        sort_by=sort_by,
        order=order,
    )
    return [to_response(client) for client in clients]


@router.get("/{client_id}", response_model=ClientExpediteurResponse)
def get_client(
    client_id: int,
    service: ClientExpediteurService = Depends(get_client_service),
):
    client = service.get_client(client_id)
    return to_response(client)


@router.put("/{client_id}", response_model=ClientExpediteurResponse)
def update_client(
    client_id: int,
    data: ClientExpediteurUpdate,
    service: ClientExpediteurService = Depends(get_client_service),
):
    client = service.update_client(client_id, data)
    return to_response(client)


@router.delete("/{client_id}")
def delete_client(
    client_id: int,
    service: ClientExpediteurService = Depends(get_client_service),
):
    return service.delete_client(client_id)