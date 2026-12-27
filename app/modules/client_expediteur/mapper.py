from app.modules.client_expediteur.schemas import ClientExpediteurResponse


def to_response(client):
    return ClientExpediteurResponse.model_validate(client)