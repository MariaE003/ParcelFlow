from types import SimpleNamespace
import pytest

from app.core.exceptions import BadRequestException, ForbiddenException, NotFoundException
from app.modules.colis.schemas import ColisCreate, ColisUpdate
from app.modules.colis.service import ColisService


class FakeDB:
    def refresh(self, obj):
        if getattr(obj, "id", None) is None:
            obj.id = 1


class FakeColisRepository:
    def __init__(self):
        self.db = FakeDB()
        self.items = {}
        self.historiques = []
        self.committed = False
        self.rolled_back = False
        self._next_id = 1

    def create(self, colis):
        colis.id = self._next_id
        self._next_id += 1
        if not getattr(colis, "statut", None):
            colis.statut = "créé"
        self.items[colis.id] = colis
        return colis

    def add_historique(self, historique):
        self.historiques.append(historique)
        return historique

    def get_by_id(self, colis_id):
        return self.items.get(colis_id)

    def get_all(self, **kwargs):
        return list(self.items.values())

    def update(self, colis):
        self.items[colis.id] = colis
        return colis

    def delete(self, colis):
        self.items.pop(colis.id, None)

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled_back = True


def test_create_colis_creates_historique(gestionnaire_user):
    repo = FakeColisRepository()
    service = ColisService(repo)
    payload = ColisCreate(
        description="Colis test",
        poids=2.5,
        priorite="normale",
        ville_destination="Casablanca",
        id_client_expediteur=20,
        id_destinataire=5,
        id_livreur=10,
        id_zone=1,
    )

    created = service.create_colis(payload, current_user=gestionnaire_user)

    assert created.id == 1
    assert repo.committed is True
    assert len(repo.historiques) == 1
    assert repo.historiques[0].id_colis == created.id


def test_create_colis_invalid_poids_raises_bad_request(gestionnaire_user):
    repo = FakeColisRepository()
    service = ColisService(repo)
    payload = ColisCreate(
        description="Colis invalide",
        poids=0,
        priorite="normale",
        ville_destination="Rabat",
        id_client_expediteur=20,
        id_destinataire=5,
        id_livreur=None,
        id_zone=1,
    )

    with pytest.raises(BadRequestException):
        service.create_colis(payload, current_user=gestionnaire_user)


def test_get_colis_not_found(gestionnaire_user):
    repo = FakeColisRepository()
    service = ColisService(repo)

    with pytest.raises(NotFoundException):
        service.get_colis(999, current_user=gestionnaire_user)


def test_client_cannot_access_other_client_colis(client_user):
    repo = FakeColisRepository()
    repo.items[1] = SimpleNamespace(
        id=1,
        statut="créé",
        id_client_expediteur=999,
        id_livreur=10,
    )
    service = ColisService(repo)

    with pytest.raises(ForbiddenException):
        service.get_colis(1, current_user=client_user)


def test_update_colis_status_adds_historique(livreur_user):
    repo = FakeColisRepository()
    repo.items[1] = SimpleNamespace(
        id=1,
        description="Colis",
        poids=1.5,
        statut="créé",
        priorite="normale",
        ville_destination="Marrakech",
        id_client_expediteur=20,
        id_destinataire=5,
        id_livreur=10,
        id_zone=1,
    )
    service = ColisService(repo)

    updated = service.update_colis(
        1, ColisUpdate(statut="en_transit"), current_user=livreur_user
    )

    assert updated.statut == "en_transit"
    assert len(repo.historiques) == 1
    assert repo.historiques[0].statut == "en_transit"