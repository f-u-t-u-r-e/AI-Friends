import uuid

from rest_framework.response import Response


def new_request_id():
    return uuid.uuid4().hex


def success_payload(data=None, request_id=None):
    payload = {
        'result': 'success',
        'request_id': request_id or new_request_id(),
    }
    if data:
        payload.update(data)
    return payload


def error_payload(error_code, message, request_id=None, data=None):
    payload = {
        'result': 'error',
        'error_code': error_code,
        'message': message,
        'request_id': request_id or new_request_id(),
    }
    if data:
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
