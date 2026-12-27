from pydantic import BaseModel, ConfigDict, EmailStr


class ClientExpediteurCreate(BaseModel):

    nom: str
    prenom: str
    email: EmailStr
    telephone: str
    adresse: str


class ClientExpediteurUpdate(BaseModel):

    nom: str | None = None
    prenom: str | None = None
    email: EmailStr | None = None
    telephone: str | None = None
    adresse: str | None = None


class ClientExpediteurResponse(BaseModel):

    id: int
    nom: str
    prenom: str
    email: EmailStr
    telephone: str
    adresse: str

    model_config = ConfigDict(from_attributes=True)