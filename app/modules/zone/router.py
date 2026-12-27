from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.zone.mapper import to_zone_response
from app.modules.zone.repository import ZoneRepository
from app.modules.zone.schemas import ZoneCreate, ZoneResponse, ZoneUpdate
from app.modules.zone.service import ZoneService

router = APIRouter(
    prefix="/zones",
    tags=["Zones"],
)


def get_zone_service(db: Session = Depends(get_db)) -> ZoneService:
    return ZoneService(ZoneRepository(db))


@router.post("/", response_model=ZoneResponse, status_code=status.HTTP_201_CREATED)
def create_zone(data: ZoneCreate, service: ZoneService = Depends(get_zone_service)):
    zone = service.create(data)
    return to_zone_response(zone)


@router.get("/", response_model=list[ZoneResponse])
def get_all_zones(
    skip: int = 0,
    limit: int = 100,
    search: str | None = None,
    sort_by: str = Query(default="id"),
    order: str = Query(default="asc", pattern="^(asc|desc)$"),
    service: ZoneService = Depends(get_zone_service),
):
    zones = service.get_all(
        skip=skip,
        limit=limit,
        search=search,
        sort_by=sort_by,
        order=order,
    )
    return [to_zone_response(z) for z in zones]


@router.get("/{zone_id}", response_model=ZoneResponse)
def get_zone(zone_id: int, service: ZoneService = Depends(get_zone_service)):
    zone = service.get_by_id(zone_id)
    return to_zone_response(zone)


@router.put("/{zone_id}", response_model=ZoneResponse)
def update_zone(
    zone_id: int,
    data: ZoneUpdate,
    service: ZoneService = Depends(get_zone_service),
):
    zone = service.update(zone_id, data)
    return to_zone_response(zone)


@router.delete("/{zone_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_zone(zone_id: int, service: ZoneService = Depends(get_zone_service)):
    service.delete(zone_id)