from types import SimpleNamespace
import pytest

from app.core.exceptions import BadRequestException, ForbiddenException, NotFoundException
from app.modules.auth.enums import UserRole
from app.modules.colis.schemas import ColisCreate, ColisUpdate
from app.modules.colis.service import ColisService
from app.modules.historique_livraison.schemas import HistoriqueUpdate
from app.modules.historique_livraison.service import HistoriqueService


class FakeDB:
    def refresh(self, obj):
        if getattr(obj, "id", None) is None:
            obj.id = 1


class FakeColisRepo:
    def __init__(self):
        self.db = FakeDB()
        self.items = {}
        self.historiques = []
        self._next = 1

    def create(self, colis):
        colis.id = self._next
        self._next += 1
        colis.statut = getattr(colis, "statut", None) or "créé"
        self.items[colis.id] = colis
        return colis

    def add_historique(self, h):
        self.historiques.append(h)
        return h

    def get_by_id(self, cid):
        return self.items.get(cid)

    def get_all(self, **kwargs):
        return list(self.items.values())

    def update(self, colis):
        self.items[colis.id] = colis
        return colis

    def delete(self, colis):
        self.items.pop(colis.id, None)

    def commit(self):
        pass

    def rollback(self):
        pass


class FakeHistRepo:
    def __init__(self):
        self.db = FakeDB()
        self.items = {
            1: SimpleNamespace(id=1, statut="créé", commentaire="init", id_colis=1)
        }

    def create(self, h):
        h.id = 2
        self.items[2] = h
        return h

    def get_all(self):
        return list(self.items.values())

    def get_by_id(self, hid):
        return self.items.get(hid)

    def update(self, h):
        self.items[h.id] = h
        return h

    def delete(self, h):
        self.items.pop(h.id, None)

    def commit(self):
        pass

    def rollback(self):
        pass


def test_colis_service_ownership_and_filters():
    repo = FakeColisRepo()
    svc = ColisService(repo)

    client = SimpleNamespace(id=3, role=UserRole.CLIENT_EXPEDITEUR, client_expediteur_id=20, livreur_id=None)
    livreur = SimpleNamespace(id=2, role=UserRole.LIVREUR, client_expediteur_id=None, livreur_id=10)
    gestionnaire = SimpleNamespace(id=1, role=UserRole.GESTIONNAIRE, client_expediteur_id=None, livreur_id=None)

    c = svc.create_colis(
        ColisCreate(
            description="Colis A",
            poids=1.2,
            priorite="normale",
            ville_destination="Rabat",
            id_client_expediteur=999,
            id_destinataire=1,
            id_livreur=10,
            id_zone=1,
        ),
        current_user=client,
    )
    assert c.id_client_expediteur == 20

    assert len(svc.get_all_colis(current_user=client)) == 1
    assert len(svc.get_all_colis(current_user=livreur)) == 1
    assert len(svc.get_all_colis(current_user=gestionnaire)) == 1

    with pytest.raises(ForbiddenException):
        svc.update_colis(c.id, ColisUpdate(id_livreur=99), current_user=livreur)

    with pytest.raises(BadRequestException):
        svc.update_colis(c.id, ColisUpdate(poids=-1), current_user=gestionnaire)

    assert svc.delete_colis(c.id)["message"]


def test_historique_service_update_and_delete():
    repo = FakeHistRepo()
    svc = HistoriqueService(repo)

    assert len(svc.get_all()) == 1
    updated = svc.update(1, HistoriqueUpdate(statut="livré", commentaire="ok"))
    assert updated.statut == "livré"

    with pytest.raises(BadRequestException):
        svc.update(1, HistoriqueUpdate(statut="  "))

    assert svc.delete(1)["message"]
    with pytest.raises(NotFoundException):
        svc.get_by_id(1)