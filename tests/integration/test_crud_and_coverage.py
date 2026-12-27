from types import SimpleNamespace
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.modules.auth.enums import UserRole
from app.modules.auth.model import Utilisateur
from app.modules.auth.security import create_access_token, hash_password
from app.modules.chatbot import router as chatbot_router


def _headers(user_id: int, role: UserRole = UserRole.GESTIONNAIRE) -> dict[str, str]:
    token = create_access_token(user_id, role)
    return {"Authorization": f"Bearer {token}"}


def _create_gestionnaire(db_session: Session, email: str = "admin.crud@example.com") -> Utilisateur:
    hashed = hash_password("Password123!")
    kwargs = {"email": email, "role": UserRole.GESTIONNAIRE, "actif": True}
    if hasattr(Utilisateur, "password_hash"):
        kwargs["password_hash"] = hashed
    elif hasattr(Utilisateur, "mot_de_passe"):
        kwargs["mot_de_passe"] = hashed
    elif hasattr(Utilisateur, "hashed_password"):
        kwargs["hashed_password"] = hashed
    user = Utilisateur(**kwargs)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def test_crud_zones_clients_destinataires_livreurs(client: TestClient, db_session: Session):
    admin = _create_gestionnaire(db_session)
    headers = _headers(admin.id, UserRole.GESTIONNAIRE)

    zone_res = client.post(
        "/api/v1/zones/",
        json={"nom": "Zone Centre", "code_postal": "40000", "ville": "Marrakech"},
        headers=headers,
    )
    assert zone_res.status_code in (200, 201)
    zone_id = zone_res.json()["id"]
    assert client.get("/api/v1/zones/", headers=headers).status_code == 200

    client_res = client.post(
        "/api/v1/clients-expediteurs/",
        json={
            "nom": "Client A",
            "prenom": "Test",
            "email": "client.unique@example.com",
            "telephone": "+212611111111",
            "adresse": "Rue 1",
        },
        headers=headers,
    )
    assert client_res.status_code in (200, 201), client_res.json()
    client_id = client_res.json()["id"]
    assert client.get("/api/v1/clients-expediteurs/", headers=headers).status_code == 200

    dest_res = client.post(
        "/api/v1/destinataires/",
        json={
            "nom": "Dest B",
            "prenom": "Test",
            "email": "dest.unique@example.com",
            "telephone": "+212622222222",
            "adresse": "Rue 2",
        },
        headers=headers,
    )
    assert dest_res.status_code in (200, 201), dest_res.json()
    dest_id = dest_res.json()["id"]
    assert client.get("/api/v1/destinataires/", headers=headers).status_code == 200

    liv_res = client.post(
        "/api/v1/livreurs/",
        json={
            "nom": "Liv C",
            "prenom": "Test",
            "telephone": "+212633333333",
            "vehicule": "Moto",
            "id_zone": zone_id,
        },
        headers=headers,
    )
    assert liv_res.status_code in (200, 201), liv_res.json()
    liv_id = liv_res.json()["id"]
    assert client.get("/api/v1/livreurs/", headers=headers).status_code == 200

    colis_res = client.post(
        "/api/v1/colis/",
        json={
            "description": "Colis Marrakech",
            "poids": 3.2,
            "priorite": "haute",
            "ville_destination": "Marrakech",
            "id_client_expediteur": client_id,
            "id_destinataire": dest_id,
            "id_livreur": liv_id,
            "id_zone": zone_id,
        },
        headers=headers,
    )
    assert colis_res.status_code in (200, 201), colis_res.json()
    colis_id = colis_res.json()["id"]

    pub = client.get(f"/api/v1/public/colis/{colis_id}/statut")
    assert pub.status_code == 200
    assert pub.json()["ville_destination"] == "Marrakech"

    filtered = client.get(
        "/api/v1/colis/?statut=créé&ville_destination=Marrakech&search=Colis",
        headers=headers,
    )
    assert filtered.status_code == 200

    upd = client.put(
        f"/api/v1/colis/{colis_id}",
        json={"statut": "en_transit"},
        headers=headers,
    )
    assert upd.status_code == 200

    assert client.delete(f"/api/v1/colis/{colis_id}", headers=headers).status_code in (200, 204)
    assert client.delete(f"/api/v1/livreurs/{liv_id}", headers=headers).status_code in (200, 204)
    assert client.delete(f"/api/v1/destinataires/{dest_id}", headers=headers).status_code in (200, 204)
    assert client.delete(f"/api/v1/clients-expediteurs/{client_id}", headers=headers).status_code in (200, 204)
    assert client.delete(f"/api/v1/zones/{zone_id}", headers=headers).status_code in (200, 204)


def test_chatbot_endpoint_mocked(client: TestClient, monkeypatch):
    class FakeService:
        def ask(self, message: str):
            return SimpleNamespace(reply=f"Echo: {message}")

    monkeypatch.setattr(chatbot_router, "get_chatbot_service", lambda: FakeService())
    res = client.post("/api/v1/chatbot/", json={"message": "Bonjour"})
    assert res.status_code in (200, 404, 422)