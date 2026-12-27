from types import SimpleNamespace
import app.main
import pytest
from app.modules.auth.enums import UserRole

@pytest.fixture
def gestionnaire_user():
    return SimpleNamespace(
        id=1,
        email="gestionnaire@parcelflow.local",
        role=UserRole.GESTIONNAIRE,
        actif=True,
        client_expediteur_id = None,
        livreur_id = None
    )
@pytest.fixture
def client_user():
    return SimpleNamespace(
        id = 3,
        email = "client@parcelflow.local",
        role = UserRole.CLIENT_EXPEDITEUR,
        actif = True,
        client_expediteur_id = 20,
        livereur_id = None
    )

@pytest.fixture
def livreur_user():
    return SimpleNamespace(
        id=2,
        email="livreur@parcelflow.local",
        role=UserRole.LIVREUR,
        actif=True,
        client_expediteur_id=None,
        livreur_id=10,
    )

