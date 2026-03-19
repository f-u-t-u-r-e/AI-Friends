from django.conf import settings
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from web.views.utils.api_response import (
    error_response,
    internal_error_response,
    new_request_id,
    success_response,
)


class RefreshTokenView(APIView):
    def post(self, request):
        request_id = new_request_id()
        refresh_token = request.COOKIES.get('refresh_token')
        if not refresh_token:
            return error_response(
                error_code='AUTH_EXPIRED',
                message='refresh token不存在',
                request_id=request_id,
                status=401,
            )

        try:
            refresh = RefreshToken(refresh_token)
        except TokenError:
            return error_response(
                error_code='AUTH_EXPIRED',
                message='refresh token过期了',
                request_id=request_id,
                status=401,
            )
        except Exception:
            return internal_error_response(request_id=request_id)

        response = success_response(
            data={
                'access': str(refresh.access_token),
            },
            request_id=request_id,
        )
        if settings.SIMPLE_JWT['ROTATE_REFRESH_TOKENS']:
            refresh.set_jti()
            response.set_cookie(
                key='refresh_token',
                value=str(refresh),
                httponly=True,
                samesite='Lax',
                secure=settings.COOKIE_SECURE,
                max_age=86400 * 7,
            )
        return response
