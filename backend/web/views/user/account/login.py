from django.conf import settings
from django.contrib.auth import authenticate
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from web.models.user import UserProfile
from web.views.serializers import LoginSerializer, first_error_message
from web.views.utils.api_response import (
    error_response,
    internal_error_response,
    new_request_id,
    success_response,
)


class LoginView(APIView):
    def post(self, request, *args, **kwargs):
        request_id = new_request_id()

        serializer = LoginSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                error_code='INVALID_PARAMS',
                message=first_error_message(serializer.errors) or '用户名和密码不能为空',
                request_id=request_id,
            )

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']
        user = authenticate(username=username, password=password)
        if not user:
            return error_response(
                error_code='INVALID_CREDENTIALS',
                message='用户名或密码错误',
                request_id=request_id,
            )

        try:
            user_profile = UserProfile.objects.get(user=user)
            refresh = RefreshToken.for_user(user)
        except UserProfile.DoesNotExist:
            return error_response(
                error_code='USER_PROFILE_NOT_FOUND',
                message='用户资料不存在',
                request_id=request_id,
                status=404,
            )
        except Exception:
            return internal_error_response(request_id=request_id)

        response = success_response(
            data={
                'access': str(refresh.access_token),
                'user_id': user.id,
                'username': user.username,
                'photo': user_profile.photo.url,
                'profile': user_profile.profile,
            },
            request_id=request_id,
        )
        response.set_cookie(
            key='refresh_token',
            value=str(refresh),
            httponly=True,
            samesite='Lax',
            secure=settings.COOKIE_SECURE,
            max_age=86400 * 7,
        )
        return response
