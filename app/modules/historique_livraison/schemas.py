from pydantic import BaseModel, ConfigDict
from datetime import datetime


class HistoriqueCreate(BaseModel):
    statut: str
    commentaire: str | None = None
    id_colis: int


class HistoriqueUpdate(BaseModel):
    statut: str | None = None
    commentaire: str | None = None


class HistoriqueResponse(BaseModel):
    id: int
    statut: str
    commentaire: str | None
    date_changement: datetime
    id_colis: int

    model_config = ConfigDict(from_attributes=True)