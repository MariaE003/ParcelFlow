from pydantic import BaseModel, ConfigDict
from datetime import datetime


class ColisCreate(BaseModel):
    description: str
    poids: float
    priorite: str = "normale"
    ville_destination: str

    id_client_expediteur: int
    id_destinataire: int
    id_livreur: int | None = None
    id_zone: int


class ColisUpdate(BaseModel):
    description: str | None = None
    poids: float | None = None
    statut: str | None = None
    priorite: str | None = None
    ville_destination: str | None = None
    id_livreur: int | None = None
    id_client_expediteur: int | None = None
    id_destinataire: int | None = None
    id_zone: int | None = None


class ColisResponse(BaseModel):
    id: int
    description: str
    poids: float
    statut: str
    priorite: str
    ville_destination: str
    date_creation: datetime

    id_client_expediteur: int
    id_destinataire: int
    id_livreur: int | None
    id_zone: int

    model_config = ConfigDict(from_attributes=True)

class PublicColisStatusResponse(BaseModel):
    id: int
    statut: str
    ville_destination: str
    derniere_mise_a_jour: datetime