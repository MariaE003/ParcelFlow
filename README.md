# ParcelFlow API

API REST de gestion et de suivi de colis construite avec **FastAPI**, **SQLAlchemy** (`pg8000` / PostgreSQL), **Pydantic v2**, **Alembic** et **Docker**.

## Fonctionnalités principales

- **Authentification & Sécurité :** JWT (`PyJWT`), hachage de mots de passe avec Argon2 (`pwdlib[argon2]`) et contrôle d'accès par rôles (RBAC : `GESTIONNAIRE`, `LIVREUR`, `CLIENT_EXPEDITEUR`).
- **Gestion métier (CRUD) :** Colis, historiques de livraison, clients expéditeurs, destinataires, livreurs et zones.
- **Suivi public :** Consultation du statut d'un colis via `/api/v1/public/colis/{id}/statut`.
- **Assistant (Chatbot) :** Intégration d'un service de chat dédié.
- **Intégrité relationnelle :** Suppression en cascade (`ON DELETE CASCADE` / `cascade="all, delete-orphan"`) entre `colis` et `historiques_livraison`.

## Structure du projet

```text
ParcelFlow/
├── alembic/                  # Migrations de base de données
├── app/
│   ├── core/                 # Configuration, base DB, exceptions, handlers
│   ├── modules/
│   │   ├── auth/             # JWT, Argon2, RBAC, modèles et routes
│   │   ├── chatbot/          # Client, service et routes chatbot
│   │   ├── client_expediteur/
│   │   ├── colis/            # CRUD + public_router
│   │   ├── destinataire/
│   │   ├── historique_livraison/
│   │   ├── livreur/
│   │   └── zone/
│   └── main.py
├── tests/
│   ├── unit/                 # Tests unitaires
│   └── integration/          # Tests d'intégration (PostgreSQL de test)
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

## Démarrage rapide avec Docker

1. Copier le fichier d'environnement et renseigner les secrets (`JWT_SECRET_KEY`, `GROQ_API_KEY`, etc.) :

```powershell
Copy-Item .env.example .env
```

2. Construire et démarrer les services :

```powershell
docker compose up -d --build
docker compose ps
```

3. Appliquer les migrations Alembic :

```powershell
docker compose exec backend alembic upgrade head
docker compose exec backend alembic current
```

4. Accéder à la documentation interactive :

- Swagger UI : `http://localhost:8001/docs`
- Exemple de check public : `http://localhost:8001/api/v1/public/colis/1/statut`

## Développement local & Tests

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

$env:TEST_DATABASE_URL="postgresql+pg8000://postgres:maria@localhost:5432/ParcelFlow_test"
pytest tests/unit tests/integration -v --cov=app/modules --cov-report=term-missing --cov-report=html --cov-fail-under=80
```

## Commandes Docker utiles

```powershell
docker compose logs -f backend   # Logs en direct
docker compose down              # Arrêt sans supprimer le volume PostgreSQL
docker compose down -v             # Arrêt avec suppression du volume pgdata
```