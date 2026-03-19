from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from web.models.friend import Friend
from web.views.serializers import FriendRemoveSerializer, first_error_message
from web.views.utils.api_response import (
    error_response,
    internal_error_response,
    new_request_id,
    success_response,
)


class RemoveFriendView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        request_id = new_request_id()
        serializer = FriendRemoveSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                error_code='INVALID_PARAMS',
                message=first_error_message(serializer.errors) or '请求参数不合法',
                request_id=request_id,
            )

        friend_id = serializer.validated_data['friend_id']
        try:
            deleted_count, _ = Friend.objects.filter(
                id=friend_id,
                me__user=request.user,
            ).delete()
        except Exception:
            return internal_error_response(request_id=request_id)

        if deleted_count == 0:
            return error_response(
                error_code='FRIEND_NOT_FOUND',
                message='好友不存在',
                request_id=request_id,
                status=404,
            )

        return success_response(request_id=request_id)
