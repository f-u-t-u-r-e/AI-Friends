from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from web.models.character import Character
from web.views.serializers import CharacterGetSingleQuerySerializer, first_error_message
from web.views.utils.api_response import (
    error_response,
    internal_error_response,
    new_request_id,
    success_response,
)


def mask_api_key(value):
    key = (value or '').strip()
    if not key:
        return ''
    if len(key) <= 8:
        return '*' * len(key)
    return f'{key[:4]}{"*" * (len(key) - 8)}{key[-4:]}'


class GetSingleCharacterView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        request_id = new_request_id()
        serializer = CharacterGetSingleQuerySerializer(data=request.query_params)
        if not serializer.is_valid():
            return error_response(
                error_code='INVALID_PARAMS',
                message=first_error_message(serializer.errors) or '请求参数格式错误',
                request_id=request_id,
            )

        character_id = serializer.validated_data['character_id']
        try:
            character = Character.objects.get(id=character_id, author__user=request.user)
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
                'character': {
                    'id': character.id,
                    'name': character.name,
                    'profile': character.profile,
                    'persona': character.persona,
                    'model_name': character.model_name,
                    'api_base': character.api_base,
                    'api_key_masked': mask_api_key(character.api_key),
                    'has_api_key': bool((character.api_key or '').strip()),
                    'photo': character.photo.url,
                    'background_image': character.background_image.url,
                },
            },
            request_id=request_id,
        )
