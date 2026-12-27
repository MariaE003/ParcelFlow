from app.core.exceptions import ConflictException, NotFoundException
from app.modules.livreur.model import Livreur
from app.modules.livreur.repository import LivreurRepository
from app.modules.livreur.schemas import LivreurCreate, LivreurUpdate


class LivreurService:

    def __init__(self, repository: LivreurRepository):
        self.repository = repository

    def create_livreur(self, data: LivreurCreate) -> Livreur:
        if self.repository.get_by_telephone(data.telephone):
            raise ConflictException("Ce numéro de téléphone existe déjà")

        livreur = Livreur(
            nom=data.nom,
            prenom=data.prenom,
            telephone=data.telephone,
            vehicule=data.vehicule,
            id_zone=data.id_zone,
        )

        try:
            created = self.repository.create(livreur)
            self.repository.commit()
            self.repository.db.refresh(created)
            return created
        except Exception:
            self.repository.rollback()
            raise

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        search: str | None = None,
        id_zone: int | None = None,
        sort_by: str = "id",
        order: str = "asc",
    ) -> list[Livreur]:
        return self.repository.get_all(
            skip=skip,
            limit=limit,
            search=search,
            id_zone=id_zone,
            sort_by=sort_by,
            order=order,
        )

    def get_by_id(self, livreur_id: int) -> Livreur:
        livreur = self.repository.get_by_id(livreur_id)
        if livreur is None:
            raise NotFoundException("Livreur introuvable")
        return livreur

    def update_livreur(self, livreur_id: int, data: LivreurUpdate) -> Livreur:
        livreur = self.get_by_id(livreur_id)
        update_data = data.model_dump(exclude_unset=True)

        if "telephone" in update_data:
            existing = self.repository.get_by_telephone(update_data["telephone"])
            if existing and existing.id != livreur_id:
                raise ConflictException("Ce numéro de téléphone existe déjà")

        for key, value in update_data.items():
            setattr(livreur, key, value)

        try:
            updated = self.repository.update(livreur)
            self.repository.commit()
            self.repository.db.refresh(updated)
            return updated
        except Exception:
            self.repository.rollback()
            raise

    def delete_livreur(self, livreur_id: int) -> dict:
        livreur = self.get_by_id(livreur_id)

        try:
            self.repository.delete(livreur)
            self.repository.commit()
            return {"message": "Livreur supprimé avec succès"}
        except Exception:
            self.repository.rollback()
            raise