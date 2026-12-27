import pytest

from app.core.exceptions import BadRequestException, NotFoundException
from app.modules.historique_livraison.schemas import HistoriqueCreate
from app.modules.historique_livraison.service import HistoriqueService


class FakeDB:
    def refresh(self, obj):
        if getattr(obj, "id", None) is None:
            obj.id = 1


class FakeHistoriqueRepository:
    def __init__(self):
        self.db = FakeDB()
        self.items = {}
        self._next_id = 1

    def create(self, item):
        item.id = self._next_id
        self._next_id += 1
        self.items[item.id] = item
        return item

    def get_all(self):
        return list(self.items.values())

    def get_by_id(self, item_id):
        return self.items.get(item_id)

    def update(self, item):
        self.items[item.id] = item
        return item

    def delete(self, item):
        self.items.pop(item.id, None)

    def commit(self):
        pass

    def rollback(self):
        pass


def test_create_historique_ok():
    repo = FakeHistoriqueRepository()
    service = HistoriqueService(repo)
    created = service.create_historique(
        HistoriqueCreate(statut="livré", commentaire="OK", id_colis=1)
    )
    assert created.id == 1
    assert created.statut == "livré"


def test_create_historique_empty_statut_raises():
    repo = FakeHistoriqueRepository()
    service = HistoriqueService(repo)
    with pytest.raises(BadRequestException):
        service.create_historique(
            HistoriqueCreate(statut="   ", commentaire=None, id_colis=1)
        )


def test_get_historique_not_found():
    repo = FakeHistoriqueRepository()
    service = HistoriqueService(repo)
    with pytest.raises(NotFoundException):
        service.get_by_id(42)