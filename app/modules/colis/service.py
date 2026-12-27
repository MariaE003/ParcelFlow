import logging

from app.core.exceptions import BadRequestException, ForbiddenException, NotFoundException
from app.modules.auth.enums import UserRole
from app.modules.auth.model import Utilisateur
from app.modules.colis.model import Colis
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import ColisCreate, ColisUpdate
from app.modules.historique_livraison.model import HistoriqueLivraison

logger = logging.getLogger(__name__)


def _check_colis_access(colis: Colis, current_user: Utilisateur | None) -> None:
    if current_user is None or current_user.role == UserRole.GESTIONNAIRE:
        return
    if current_user.role == UserRole.LIVREUR:
        if current_user.livreur_id is None or colis.id_livreur != current_user.livreur_id:
            raise ForbiddenException("Accès refusé à ce colis")
        return
    if current_user.role == UserRole.CLIENT_EXPEDITEUR:
        client_id = getattr(current_user, "client_expediteur_id", None)
        if client_id is None or colis.id_client_expediteur != client_id:
            raise ForbiddenException("Accès refusé à ce colis")
        return
    raise ForbiddenException("Rôle non autorisé")


class ColisService:

    def __init__(self, repository: ColisRepository):
        self.repository = repository

    def create_colis(
        self, data: ColisCreate, current_user: Utilisateur | None = None
    ) -> Colis:
        if data.poids <= 0:
            raise BadRequestException("Le poids doit être supérieur à 0")

        expediteur_id = data.id_client_expediteur
        if current_user is not None and current_user.role == UserRole.CLIENT_EXPEDITEUR:
            client_id = getattr(current_user, "client_expediteur_id", None)
            if client_id is None:
                raise ForbiddenException("Compte client expéditeur non lié")
            expediteur_id = client_id

        colis = Colis(
            description=data.description,
            poids=data.poids,
            priorite=data.priorite,
            ville_destination=data.ville_destination,
            id_client_expediteur=expediteur_id,
            id_destinataire=data.id_destinataire,
            id_livreur=data.id_livreur,
            id_zone=data.id_zone,
        )

        try:
            created = self.repository.create(colis)

            historique = HistoriqueLivraison(
                id_colis=created.id,
                statut=created.statut,
                commentaire="Colis créé",
            )
            self.repository.add_historique(historique)

            self.repository.commit()
            self.repository.db.refresh(created)
            logger.info("Colis créé id=%s statut=%s", created.id, created.statut)
            return created
        except Exception:
            self.repository.rollback()
            raise

    def get_all_colis(
        self,
        skip: int = 0,
        limit: int = 100,
        statut: str | None = None,
        priorite: str | None = None,
        id_zone: int | None = None,
        ville_destination: str | None = None,
        search: str | None = None,
        sort_by: str = "date_creation",
        order: str = "desc",
        current_user: Utilisateur | None = None,
    ) -> list[Colis]:
        colis_list = self.repository.get_all(
            skip=skip,
            limit=limit,
            statut=statut,
            priorite=priorite,
            id_zone=id_zone,
            ville_destination=ville_destination,
            search=search,
            sort_by=sort_by,
            order=order,
        )

        if current_user is None or current_user.role == UserRole.GESTIONNAIRE:
            return colis_list
        if current_user.role == UserRole.LIVREUR:
            return [c for c in colis_list if c.id_livreur == current_user.livreur_id]
        if current_user.role == UserRole.CLIENT_EXPEDITEUR:
            client_id = getattr(current_user, "client_expediteur_id", None)
            return [c for c in colis_list if c.id_client_expediteur == client_id]
        return []

    def get_colis(
        self, colis_id: int, current_user: Utilisateur | None = None
    ) -> Colis:
        colis = self.repository.get_by_id(colis_id)
        if colis is None:
            raise NotFoundException("Colis introuvable")
        _check_colis_access(colis, current_user)
        return colis

    def update_colis(
        self,
        colis_id: int,
        data: ColisUpdate,
        current_user: Utilisateur | None = None,
    ) -> Colis:
        colis = self.get_colis(colis_id, current_user=current_user)
        ancien_statut = colis.statut
        ancien_livreur = colis.id_livreur
        update_data = data.model_dump(exclude_unset=True)

        if current_user is not None and current_user.role == UserRole.LIVREUR:
            forbidden_fields = {"id_livreur", "id_client_expediteur", "id_destinataire", "id_zone"}
            if forbidden_fields.intersection(update_data.keys()):
                raise ForbiddenException("Un livreur ne peut pas modifier l'affectation ou les relations du colis")

        if "poids" in update_data and update_data["poids"] is not None and update_data["poids"] <= 0:
            raise BadRequestException("Le poids doit être supérieur à 0")

        for key, value in update_data.items():
            setattr(colis, key, value)

        try:
            updated = self.repository.update(colis)

            if "statut" in update_data and update_data["statut"] and update_data["statut"] != ancien_statut:
                historique = HistoriqueLivraison(
                    id_colis=updated.id,
                    statut=updated.statut,
                    commentaire=f"Statut modifié : {ancien_statut} -> {updated.statut}",
                )
                self.repository.add_historique(historique)

            self.repository.commit()
            self.repository.db.refresh(updated)

            if "id_livreur" in update_data and update_data["id_livreur"] != ancien_livreur:
                logger.info("Colis id=%s affecté au livreur id=%s", updated.id, updated.id_livreur)
            if "statut" in update_data and update_data["statut"] != ancien_statut:
                logger.info("Colis id=%s statut %s -> %s", updated.id, ancien_statut, updated.statut)

            return updated
        except Exception:
            self.repository.rollback()
            raise

    def delete_colis(self, colis_id: int) -> dict:
        colis = self.get_colis(colis_id)

        try:
            self.repository.delete(colis)
            self.repository.commit()
            logger.info("Colis supprimé id=%s", colis_id)
            return {"message": "Colis supprimé avec succès"}
        except Exception:
            self.repository.rollback()
            raise