from pydantic import BaseModel, ConfigDict


class LivreurCreate(BaseModel):
    nom: str
    prenom: str
    telephone: str
    vehicule: str
    id_zone: int


class LivreurUpdate(BaseModel):
    nom: str | None = None
    prenom: str | None = None
    telephone: str | None = None
    vehicule: str | None = None
    id_zone: int | None = None


class LivreurResponse(BaseModel):
    id: int
    nom: str
    prenom: str
    telephone: str
    vehicule: str
    id_zone: int

    model_config = ConfigDict(from_attributes=True)