from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from web.models.character import Character
from web.models.user import UserProfile
from web.views.serializers import CharacterCreateSerializer, first_error_message
from web.views.utils.api_response import (
    error_response,
    internal_error_response,
    new_request_id,
    success_response,
)


class CreateCharacterView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        request_id = new_request_id()

        serializer = CharacterCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return error_response(
                error_code='INVALID_PARAMS',
                message=first_error_message(serializer.errors) or '请求参数不合法',
                request_id=request_id,
            )

        photo = request.FILES.get('photo')
        if not photo:
            return error_response(
                error_code='MISSING_PHOTO',
                message='头像不能为空',
                request_id=request_id,
            )
        background_image = request.FILES.get('background_image')
        if not background_image:
            return error_response(
                error_code='MISSING_BACKGROUND_IMAGE',
                message='聊天背景不能为空',
                request_id=request_id,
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
            character = Character.objects.create(
                author=user_profile,
                name=serializer.validated_data['name'],
                profile=serializer.validated_data['profile'],
                persona=serializer.validated_data['persona'],
                model_name=serializer.validated_data['model_name'],
                api_base=serializer.validated_data['api_base'],
                api_key=serializer.validated_data['api_key'],
                photo=photo,
                background_image=background_image,
            )
        except Exception:
            return internal_error_response(request_id=request_id)

        return success_response(
            data={'character_id': character.id},
            request_id=request_id,
        )
