import uuid

from rest_framework.response import Response


def new_request_id():
    return uuid.uuid4().hex


def success_payload(data=None, request_id=None):
    payload = {
        'result': 'success',
        'request_id': request_id or new_request_id(),
    }
    if data is not None:
        payload.update(data)
    return payload


def error_payload(error_code, message, request_id=None, data=None):
    payload = {
        'result': 'error',
        'error_code': error_code,
        'message': message,
        'request_id': request_id or new_request_id(),
    }
    if data is not None:
        payload.update(data)
    return payload


def success_response(data=None, request_id=None, status=200):
    return Response(success_payload(data=data, request_id=request_id), status=status)


def error_response(error_code, message, request_id=None, status=400, data=None):
    return Response(
        error_payload(
            error_code=error_code,
            message=message,
            request_id=request_id,
            data=data,
        ),
        status=status,
    )


def internal_error_response(request_id=None):
    return error_response(
        error_code='INTERNAL_ERROR',
        message='系统异常，请稍后重试',
        request_id=request_id,
        status=500,
    )
