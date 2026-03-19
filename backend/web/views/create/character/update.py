from django.utils.timezone import now
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from web.models.character import Character
from web.views.serializers import CharacterUpdateSerializer, first_error_message
from web.views.utils.api_response import (
    error_response,
    internal_error_response,
    new_request_id,
    success_response,
)
from web.views.utils.photo import remove_old_photo


class UpdateCharacterView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        request_id = new_request_id()
        serializer = CharacterUpdateSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                error_code='INVALID_PARAMS',
                message=first_error_message(serializer.errors) or '请求参数不合法',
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

        photo = request.FILES.get('photo')
        background_image = request.FILES.get('background_image')
        try:
            if photo:
                remove_old_photo(character.photo)
                character.photo = photo
            if background_image:
                remove_old_photo(character.background_image)
                character.background_image = background_image

            character.name = serializer.validated_data['name']
            character.profile = serializer.validated_data['profile']
            character.persona = serializer.validated_data['persona']
            character.model_name = serializer.validated_data['model_name']
            character.api_base = serializer.validated_data['api_base']

            # Missing api_key means keep existing value.
            if 'api_key' in serializer.validated_data:
                character.api_key = serializer.validated_data['api_key']

            character.update_time = now()
            character.save()
        except Exception:
            return internal_error_response(request_id=request_id)

        return success_response(
            data={'character_id': character.id},
            request_id=request_id,
        )
