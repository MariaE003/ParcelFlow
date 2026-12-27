import logging
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.core.exceptions import AppException

logger = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI) -> None:
    # @app.exception_handler(AppException)
    # async def app_exception_handler(request: Request, exc: AppException):
    #     return JSONResponse(
    #         status_code=exc.status_code,
    #         content={
    #             "error": exc.code,
    #             "detail": exc.message,
    #             "path": request.url.path,
    #         },
    #     )

    @app.exception_handler(AppException)
    async def app_exception_handler(
        request: Request,
        exc: AppException
    ) -> JSONResponse:
        error_code = getattr(exc, "code", None) or getattr(exc, "error", "APP_ERROR")
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": error_code,
                "detail": exc.message,
                "path": request.url.path,
            },
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=422,
            content={
                "error": "VALIDATION_ERROR",
                "detail": exc.errors(),
                "path": request.url.path,
            },
        )

    @app.exception_handler(IntegrityError)
    async def integrity_error_handler(request: Request, exc: IntegrityError):
        logger.warning("IntegrityError sur %s: %s", request.url.path, exc)
        return JSONResponse(
            status_code=409,
            content={
                "error": "DB_INTEGRITY_ERROR",
                "detail": "Contrainte base de données violée (doublon, valeur nulle ou clé étrangère invalide)",
                "path": request.url.path,
            },
        )

    @app.exception_handler(SQLAlchemyError)
    async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
        logger.exception("SQLAlchemyError sur %s", request.url.path)
        return JSONResponse(
            status_code=500,
            content={
                "error": "DB_ERROR",
                "detail": "Erreur base de données",
                "path": request.url.path,
            },
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception("Erreur non gérée sur %s", request.url.path)
        return JSONResponse(
            status_code=500,
            content={
                "error": "INTERNAL_SERVER_ERROR",
                "detail": "Erreur interne du serveur",
                "path": request.url.path,
            },
        )