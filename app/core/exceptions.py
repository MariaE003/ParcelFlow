class AppException(Exception):
    def __init__(self, message: str, status_code: int = 400, error: str = "APP_ERROR"):
        self.message = message
        self.status_code = status_code
        self.error = error
        super().__init__(message)


class NotFoundException(AppException):
    def __init__(self, message: str = "Ressource introuvable"):
        super().__init__(message=message, status_code=404, error="NOT_FOUND")


class ConflictException(AppException):
    def __init__(self, message: str = "Conflit de données"):
        super().__init__(message=message, status_code=409, error="CONFLICT")


class BadRequestException(AppException):
    def __init__(self, message: str = "Requête invalide"):
        super().__init__(message=message, status_code=400, error="BAD_REQUEST")


class UnauthorizedException(AppException):
    def __init__(self, message: str = "Non authentifié."):
        super().__init__(message=message, status_code=401, error="UNAUTHORIZED")


class ForbiddenException(AppException):
    def __init__(self, message: str = "Droits insuffisants."):
        super().__init__(message=message, status_code=403, error="FORBIDDEN")