from app.core.exceptions import ConflictException, NotFoundException
from app.modules.destinataire.model import Destinataire
from app.modules.destinataire.repository import DestinataireRepository
from app.modules.destinataire.schemas import DestinataireCreate, DestinataireUpdate


class DestinataireService:

    def __init__(self, repository: DestinataireRepository):
        self.repository = repository

    def create_destinataire(self, data: DestinataireCreate) -> Destinataire:
        if self.repository.get_by_email(data.email):
            raise ConflictException("Cet email existe déjà")

        destinataire = Destinataire(
            nom=data.nom,
            prenom=data.prenom,
            email=data.email,
            telephone=data.telephone,
            adresse=data.adresse,
        )

        try:
            created = self.repository.create(destinataire)
            self.repository.commit()
            self.repository.db.refresh(created)
            return created
        except Exception:
            self.repository.rollback()
            raise

    def get_all(self, skip: int = 0, limit: int = 100) -> list[Destinataire]:
        return self.repository.get_all(skip, limit)

    def get_by_id(self, destinataire_id: int) -> Destinataire:
        destinataire = self.repository.get_by_id(destinataire_id)
        if destinataire is None:
            raise NotFoundException("Destinataire introuvable")
        return destinataire

    def update_destinataire(self, destinataire_id: int, data: DestinataireUpdate) -> Destinataire:
        destinataire = self.get_by_id(destinataire_id)
        update_data = data.model_dump(exclude_unset=True)

        if "email" in update_data:
            existing = self.repository.get_by_email(update_data["email"])
            if existing and existing.id != destinataire_id:
                raise ConflictException("Cet email existe déjà")

        for key, value in update_data.items():
            setattr(destinataire, key, value)

        try:
            updated = self.repository.update(destinataire)
            self.repository.commit()
            self.repository.db.refresh(updated)
            return updated
        except Exception:
            self.repository.rollback()
            raise

    def delete_destinataire(self, destinataire_id: int) -> dict:
        destinataire = self.get_by_id(destinataire_id)

        try:
            self.repository.delete(destinataire)
            self.repository.commit()
            return {"message": "Destinataire supprimé avec succès"}
        except Exception:
            self.repository.rollback()
            raise