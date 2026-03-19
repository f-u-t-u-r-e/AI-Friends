from rest_framework.exceptions import (
    AuthenticationFailed,
    NotAuthenticated,
    NotFound,
    PermissionDenied,
    ValidationError,
)
from rest_framework.views import exception_handler as drf_exception_handler

from web.views.utils.api_response import error_payload, new_request_id


def _extract_error_message(detail):
    if isinstance(detail, dict):
        if not detail:
            return ''
        first_value = next(iter(detail.values()))
        return _extract_error_message(first_value)

    if isinstance(detail, (list, tuple)):
        if not detail:
            return ''
        return _extract_error_message(detail[0])

    return str(detail)


def _resolve_error_code(exc, status_code):
    if isinstance(exc, (NotAuthenticated, AuthenticationFailed)):
        return 'AUTH_REQUIRED'
    if isinstance(exc, PermissionDenied):
        return 'PERMISSION_DENIED'
    if isinstance(exc, NotFound):
        return 'NOT_FOUND'
    if isinstance(exc, ValidationError):
        return 'INVALID_PARAMS'
    if status_code >= 500:
        return 'INTERNAL_ERROR'
    return 'REQUEST_FAILED'


def custom_exception_handler(exc, context):
    response = drf_exception_handler(exc, context)
    if response is None:
        return response

    message = _extract_error_message(response.data)
    if not message:
        message = '请求失败，请稍后重试'

    request_id = new_request_id()
    error_code = _resolve_error_code(exc, response.status_code)
    response.data = error_payload(
        error_code=error_code,
        message=message,
        request_id=request_id,
    )
    response['X-Request-ID'] = request_id
    return response
