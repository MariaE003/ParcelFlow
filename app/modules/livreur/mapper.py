from app.modules.livreur.schemas import LivreurResponse


def to_response(livreur):
    return LivreurResponse.model_validate(livreur)