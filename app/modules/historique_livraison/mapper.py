from app.modules.historique_livraison.schemas import HistoriqueResponse


def to_response(historique):
    return HistoriqueResponse.model_validate(historique)