from app.core.exceptions import BadRequestException, NotFoundException
from app.modules.historique_livraison.model import HistoriqueLivraison
from app.modules.historique_livraison.repository import HistoriqueRepository
from app.modules.historique_livraison.schemas import HistoriqueCreate, HistoriqueUpdate


class HistoriqueService:

    def __init__(self, repository: HistoriqueRepository):
        self.repository = repository

    def create_historique(self, data: HistoriqueCreate) -> HistoriqueLivraison:
        if not data.statut.strip():
            raise BadRequestException("Le statut est obligatoire")

        historique = HistoriqueLivraison(
            statut=data.statut,
            commentaire=data.commentaire,
            id_colis=data.id_colis,
        )

        try:
            created = self.repository.create(historique)
            self.repository.commit()
            self.repository.db.refresh(created)
            return created
        except Exception:
            self.repository.rollback()
            raise

    def get_all(self) -> list[HistoriqueLivraison]:
        return self.repository.get_all()

    def get_by_id(self, historique_id: int) -> HistoriqueLivraison:
        historique = self.repository.get_by_id(historique_id)
        if historique is None:
            raise NotFoundException("Historique introuvable")
        return historique

    def update(self, historique_id: int, data: HistoriqueUpdate) -> HistoriqueLivraison:
        historique = self.get_by_id(historique_id)
        update_data = data.model_dump(exclude_unset=True)

        if "statut" in update_data and update_data["statut"] is not None and not update_data["statut"].strip():
            raise BadRequestException("Le statut ne peut pas être vide")

        for key, value in update_data.items():
            setattr(historique, key, value)

        try:
            updated = self.repository.update(historique)
            self.repository.commit()
            self.repository.db.refresh(updated)
            return updated
        except Exception:
            self.repository.rollback()
            raise

    def delete(self, historique_id: int) -> dict:
        historique = self.get_by_id(historique_id)

        try:
            self.repository.delete(historique)
            self.repository.commit()
            return {"message": "Historique supprimé avec succès"}
        except Exception:
            self.repository.rollback()
            raise