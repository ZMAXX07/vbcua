from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import logging

logger = logging.getLogger("vbcua.exceptions")

class VBCUAException(Exception):
    """Base exception class for VBCUA application exceptions."""
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code

class EntityNotFoundError(VBCUAException):
    def __init__(self, message: str):
        super().__init__(message, status_code=404)

class EntityAlreadyExistsError(VBCUAException):
    def __init__(self, message: str):
        super().__init__(message, status_code=400)

class InvalidCredentialsError(VBCUAException):
    def __init__(self, message: str = "Invalid credentials provided"):
        super().__init__(message, status_code=401)

class UnauthorizedError(VBCUAException):
    def __init__(self, message: str = "Not authorized to access this resource"):
        super().__init__(message, status_code=401)

class FileUploadError(VBCUAException):
    def __init__(self, message: str):
        super().__init__(message, status_code=400)

def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(VBCUAException)
    async def vbcua_exception_handler(request: Request, exc: VBCUAException):
        logger.warning(f"VBCUA Exception occurred: {exc.message} (status: {exc.status_code})")
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "status": "error",
                "message": exc.message
            }
        )

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.error(f"Unhandled Exception: {str(exc)}", exc_info=True)
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "message": "An internal server error occurred."
            }
        )
