import logging

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler

from .utilities import get_correlation_id

logger = logging.getLogger(__name__)


def api_exception_handler(exc, context):
    """Return a consistent error envelope for every DRF/Django error."""
    if isinstance(exc, DjangoValidationError):
        exc = ValidationError(exc.messages)
    response = exception_handler(exc, context)
    request = context.get("request")

    if response is None:
        logger.exception("Unhandled API exception", exc_info=exc)
        payload = {
            "error": {
                "code": "internal_error",
                "message": "Internal server error.",
                "details": {},
                "correlation_id": get_correlation_id(request),
            }
        }
        return Response(payload, status=500)

    detail = getattr(exc, "detail", "Error")
    code = getattr(exc, "default_code", None) or "error"
    details = detail if isinstance(detail, dict) else {}

    response.data = {
        "error": {
            "code": code,
            "message": str(detail),
            "details": details,
            "correlation_id": get_correlation_id(request),
        }
    }
    return response
