from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from web.models.friend import Friend
from web.views.serializers import FriendListQuerySerializer, first_error_message
from web.views.utils.api_response import (
    error_response,
    internal_error_response,
    new_request_id,
    success_response,
)


class GetListFriendView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        request_id = new_request_id()
        serializer = FriendListQuerySerializer(data=request.query_params)
        if not serializer.is_valid():
            return error_response(
                error_code='INVALID_PARAMS',
                message=first_error_message(serializer.errors) or '请求参数格式错误',
                request_id=request_id,
            )

        items_count = serializer.validated_data['items_count']
        try:
            friends_raw = Friend.objects.filter(
                me__user=request.user
            ).select_related('character__author__user').order_by('-update_time')[items_count: items_count + 20]

            friends = []
            for friend in friends_raw:
                character = friend.character
                author = character.author
                friends.append({
                    'id': friend.id,
                    'character': {
                        'id': character.id,
                        'name': character.name,
                        'profile': character.profile,
                        'photo': character.photo.url,
                        'background_image': character.background_image.url,
                        'author': {
                            'user_id': author.user_id,
                            'username': author.user.username,
                            'photo': author.photo.url,
                        },
                    },
                })
        except Exception:
            return internal_error_response(request_id=request_id)

        return success_response(
            data={'friends': friends},
            request_id=request_id,
        )
