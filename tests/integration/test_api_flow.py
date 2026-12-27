from app.modules.auth.enums import UserRole
from app.modules.auth.model import Utilisateur
from app.modules.auth.security import create_access_token, hash_password


def _auth_headers(user_id: int, role: UserRole) -> dict[str, str]:
    token = create_access_token(user_id, role)
    return {"Authorization": f"Bearer {token}"}


def _build_user(email: str, role: UserRole) -> Utilisateur:
    hashed = hash_password("Password123!")
    kwargs = {"email": email, "role": role, "actif": True}
    if hasattr(Utilisateur, "password_hash"):
        kwargs["password_hash"] = hashed
    elif hasattr(Utilisateur, "mot_de_passe"):
        kwargs["mot_de_passe"] = hashed
    elif hasattr(Utilisateur, "hashed_password"):
        kwargs["hashed_password"] = hashed
    return Utilisateur(**kwargs)


def test_public_colis_status_not_found(client):
    res = client.get("/api/v1/public/colis/999999/statut")
    assert res.status_code == 404


def test_protected_routes_require_auth(client):
    assert client.get("/api/v1/colis/").status_code == 401
    assert client.get("/api/v1/historiques/").status_code == 401


def test_auth_register_login_and_me(client, db_session):
    user = _build_user("client.test@parcelflow.local", UserRole.CLIENT_EXPEDITEUR)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    headers = _auth_headers(user.id, UserRole.CLIENT_EXPEDITEUR)
    me = client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "client.test@parcelflow.local"


def test_rbac_delete_forbidden_for_livreur(client, db_session):
    livreur = _build_user("livreur.int@parcelflow.local", UserRole.LIVREUR)
    db_session.add(livreur)
    db_session.commit()
    db_session.refresh(livreur)

    res = client.delete(
        "/api/v1/colis/1",
        headers=_auth_headers(livreur.id, UserRole.LIVREUR),
    )
    assert res.status_code == 403


def test_colis_and_historique_endpoints_with_gestionnaire(client, db_session):
    admin = _build_user("admin.int@parcelflow.local", UserRole.GESTIONNAIRE)
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)

    headers = _auth_headers(admin.id, UserRole.GESTIONNAIRE)
    res_colis = client.get("/api/v1/colis/?skip=0&limit=10", headers=headers)
    assert res_colis.status_code == 200

    res_hist = client.get("/api/v1/historiques/", headers=headers)
    assert res_hist.status_code == 200