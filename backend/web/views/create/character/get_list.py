from rest_framework.views import APIView

from web.models.character import Character
from web.models.user import UserProfile
from web.views.serializers import CharacterListQuerySerializer, first_error_message
from web.views.utils.api_response import (
    error_response,
    internal_error_response,
    new_request_id,
    success_response,
)


class GetListCharacterView(APIView):
    def get(self, request):
        request_id = new_request_id()
        serializer = CharacterListQuerySerializer(data=request.query_params)
        if not serializer.is_valid():
            return error_response(
                error_code='INVALID_PARAMS',
                message=first_error_message(serializer.errors) or '请求参数格式错误',
                request_id=request_id,
            )

        user_id = serializer.validated_data['user_id']
        items_count = serializer.validated_data['items_count']
        try:
            user_profile = UserProfile.objects.select_related('user').get(user_id=user_id)
            characters_raw = Character.objects.filter(
                author=user_profile
            ).select_related('author__user').order_by('-id')[items_count: items_count + 20]

            characters = []
            for character in characters_raw:
                author = character.author
                characters.append({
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
                })
        except UserProfile.DoesNotExist:
            return error_response(
                error_code='USER_PROFILE_NOT_FOUND',
                message='用户不存在',
                request_id=request_id,
                status=404,
            )
        except Exception:
            return internal_error_response(request_id=request_id)

        return success_response(
            data={
                'user_profile': {
                    'user_id': user_profile.user_id,
                    'username': user_profile.user.username,
                    'profile': user_profile.profile,
                    'photo': user_profile.photo.url,
                },
                'characters': characters,
            },
            request_id=request_id,
        )
