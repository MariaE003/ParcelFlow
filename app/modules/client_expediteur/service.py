from app.core.exceptions import ConflictException, NotFoundException
from app.modules.client_expediteur.model import ClientExpediteur
from app.modules.client_expediteur.repository import ClientExpediteurRepository
from app.modules.client_expediteur.schemas import ClientExpediteurCreate, ClientExpediteurUpdate


class ClientExpediteurService:
    def __init__(self, repository: ClientExpediteurRepository):
        self.repository = repository

    def create_client(self, data: ClientExpediteurCreate) -> ClientExpediteur:
        if self.repository.get_by_email(data.email):
            raise ConflictException("Cet email existe déjà")

        client = ClientExpediteur(
            nom=data.nom,
            prenom=data.prenom,
            email=data.email,
            telephone=data.telephone,
            adresse=data.adresse,
        )

        try:
            created = self.repository.create(client)
            self.repository.commit()
            self.repository.db.refresh(created)
            return created
        except Exception:
            self.repository.rollback()
            raise

    def get_all_clients(
        self,
        skip: int = 0,
        limit: int = 100,
        search: str | None = None,
        sort_by: str = "id",
        order: str = "asc",
    ) -> list[ClientExpediteur]:
        return self.repository.get_all(
            skip=skip,
            limit=limit,
            search=search,
            sort_by=sort_by,
            order=order,
        )

    def get_client(self, client_id: int) -> ClientExpediteur:
        client = self.repository.get_by_id(client_id)
        if client is None:
            raise NotFoundException("Client introuvable")
        return client

    def update_client(self, client_id: int, data: ClientExpediteurUpdate) -> ClientExpediteur:
        client = self.get_client(client_id)
        update_data = data.model_dump(exclude_unset=True)

        if "email" in update_data:
            existing = self.repository.get_by_email(update_data["email"])
            if existing and existing.id != client_id:
                raise ConflictException("Cet email existe déjà")

        for key, value in update_data.items():
            setattr(client, key, value)

        try:
            updated = self.repository.update(client)
            self.repository.commit()
            self.repository.db.refresh(updated)
            return updated
        except Exception:
            self.repository.rollback()
            raise

    def delete_client(self, client_id: int) -> dict:
        client = self.get_client(client_id)

        try:
            self.repository.delete(client)
            self.repository.commit()
            return {"message": "Client supprimé avec succès"}
        except Exception:
            self.repository.rollback()
            raise