from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from web.models.user import UserProfile
from web.views.utils.api_response import (
    error_response,
    internal_error_response,
    new_request_id,
    success_response,
)


class GetUserInfoView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        request_id = new_request_id()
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

        return success_response(
            data={
                'user_id': request.user.id,
                'username': request.user.username,
                'photo': user_profile.photo.url,
                'profile': user_profile.profile,
            },
            request_id=request_id,
        )
