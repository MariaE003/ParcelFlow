from fastapi import FastAPI

from app.core.exception_handlers import register_exception_handlers
from app.modules.client_expediteur.router import router as client_router
from app.modules.colis.router import router as colis_router
from app.modules.destinataire.router import router as destinataire_router
from app.modules.historique_livraison.router import router as historique_router
from app.modules.livreur.router import router as livreur_router
from app.modules.zone.router import router as zone_router
from app.modules.chatbot.router import router as chatbot_router
from app.modules.auth.router import router as auth_router
from app.modules.colis.public_router import router as public_colis_router


from app.modules.client_expediteur.model import ClientExpediteur
from app.modules.colis.model import Colis
from app.modules.destinataire.model import Destinataire
from app.modules.historique_livraison.model import HistoriqueLivraison
from app.modules.livreur.model import Livreur
from app.modules.zone.model import Zone
from app.modules.auth.model import Utilisateur


import logging

logging.basicConfig(level=logging.INFO)
app = FastAPI(title="ParcelFlow API")

register_exception_handlers(app)

app.include_router(zone_router, prefix="/api/v1")
app.include_router(colis_router, prefix="/api/v1")
app.include_router(historique_router, prefix="/api/v1")
app.include_router(client_router, prefix="/api/v1")
app.include_router(destinataire_router, prefix="/api/v1")
app.include_router(livreur_router, prefix="/api/v1")

app.include_router(chatbot_router, prefix="/api/v1")

app.include_router(auth_router, prefix="/api/v1")

app.include_router(public_colis_router, prefix="/api/v1")