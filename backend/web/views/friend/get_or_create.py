from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from web.models.character import Character
from web.models.friend import Friend
from web.models.user import UserProfile
from web.views.serializers import FriendGetOrCreateSerializer, first_error_message
from web.views.utils.api_response import (
    error_response,
    internal_error_response,
    new_request_id,
    success_response,
)


class GetOrCreateFriendView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        request_id = new_request_id()
        serializer = FriendGetOrCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                error_code='INVALID_PARAMS',
                message=first_error_message(serializer.errors) or '请求参数不合法',
                request_id=request_id,
            )

        character_id = serializer.validated_data['character_id']
        try:
            user_profile = UserProfile.objects.get(user=request.user)
            character = Character.objects.select_related('author__user').get(id=character_id)
            friend, _ = Friend.objects.get_or_create(character=character, me=user_profile)
            author = character.author
        except UserProfile.DoesNotExist:
            return error_response(
                error_code='USER_PROFILE_NOT_FOUND',
                message='用户资料不存在',
                request_id=request_id,
                status=404,
            )
        except Character.DoesNotExist:
            return error_response(
                error_code='CHARACTER_NOT_FOUND',
                message='角色不存在',
                request_id=request_id,
                status=404,
            )
        except Exception:
            return internal_error_response(request_id=request_id)

        return success_response(
            data={
                'friend': {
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
                },
            },
            request_id=request_id,
        )
