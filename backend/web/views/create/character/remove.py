from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from web.models.character import Character
from web.views.serializers import CharacterRemoveSerializer, first_error_message
from web.views.utils.api_response import (
    error_response,
    internal_error_response,
    new_request_id,
    success_response,
)
from web.views.utils.photo import remove_old_photo


class RemoveCharacterView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        request_id = new_request_id()
        serializer = CharacterRemoveSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                error_code='INVALID_PARAMS',
                message=first_error_message(serializer.errors) or '请求参数不合法',
                request_id=request_id,
            )

        character_id = serializer.validated_data['character_id']
        try:
            character = Character.objects.get(pk=character_id, author__user=request.user)
        except Character.DoesNotExist:
            return error_response(
                error_code='CHARACTER_NOT_FOUND',
                message='角色不存在',
                request_id=request_id,
                status=404,
            )
        except Exception:
            return internal_error_response(request_id=request_id)

        try:
            remove_old_photo(character.photo)
            remove_old_photo(character.background_image)
            character.delete()
        except Exception:
            return internal_error_response(request_id=request_id)

        return success_response(request_id=request_id)
