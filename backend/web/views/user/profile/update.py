from django.contrib.auth.models import User
from django.utils.timezone import now
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from web.models.user import UserProfile
from web.views.serializers import UpdateProfileSerializer, first_error_message
from web.views.utils.api_response import (
    error_response,
    internal_error_response,
    new_request_id,
    success_response,
)
from web.views.utils.photo import remove_old_photo


class UpdateProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        request_id = new_request_id()
        serializer = UpdateProfileSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                error_code='INVALID_PARAMS',
                message=first_error_message(serializer.errors) or '请求参数不合法',
                request_id=request_id,
            )

        username = serializer.validated_data['username']
        profile = serializer.validated_data['profile']
        photo = request.FILES.get('photo')

        if username != request.user.username and User.objects.filter(username=username).exists():
            return error_response(
                error_code='USERNAME_EXISTS',
                message='用户名已存在',
                request_id=request_id,
                status=409,
            )

        try:
            user_profile = UserProfile.objects.get(user=request.user)
        except UserProfile.DoesNotExist:
            return error_response(
                error_code='USER_PROFILE_NOT_FOUND',
                message='用户资料不存在',
                request_id=request_id,
                status=404,
            )
        except Exception:
            return internal_error_response(request_id=request_id)

        try:
            if photo:
                remove_old_photo(user_profile.photo)
                user_profile.photo = photo
            user_profile.profile = profile
            user_profile.update_time = now()
            user_profile.save(update_fields=['photo', 'profile', 'update_time'])

            request.user.username = username
            request.user.save(update_fields=['username'])
        except Exception:
            return internal_error_response(request_id=request_id)

        return success_response(
            data={
                'user_id': request.user.id,
                'username': request.user.username,
                'profile': user_profile.profile,
                'photo': user_profile.photo.url,
            },
            request_id=request_id,
        )
