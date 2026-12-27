from app.modules.destinataire.schemas import DestinataireResponse


def to_response(destinataire):
    return DestinataireResponse.model_validate(destinataire)