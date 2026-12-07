from rest_framework.exceptions import ValidationError
from rest_framework.views import exception_handler


def _first_message(detail):
    if isinstance(detail, dict):
        return _first_message(next(iter(detail.values())))
    if isinstance(detail, list):
        return _first_message(detail[0])
    return str(detail)


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None and isinstance(exc, ValidationError):
        response.data = {'detail': _first_message(exc.detail)}
    return response
