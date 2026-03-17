from django.utils.timezone import now
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from web.models.character import Character
from web.views.utils.photo import remove_old_photo


class UpdateCharacterView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        try:
            character_id = request.data['character_id']
            character = Character.objects.get(id=character_id, author__user=request.user)
            name = request.data.get('name', '').strip()
            profile = request.data.get('profile', '').strip()[:100000]
            persona = request.data.get('persona', '').strip()[:5000]
            model_name = request.data.get('model_name', '').strip()[:100]
            api_base = request.data.get('api_base', '').strip()[:500]
            api_key = request.data.get('api_key', '').strip()[:500]
            photo = request.FILES.get('photo', None)
            background_image = request.FILES.get('background_image', None)

            if not name:
                return Response({
                    'result': "名字不能为空"
                })
            if not profile:
                return Response({
                    'result': '角色介绍不能为空'
                })
            if not persona:
                return Response({
                    'result': '人设不能为空'
                })
            if not model_name:
                return Response({
                    'result': '模型不能为空'
                })
            if not api_base:
                return Response({
                    'result': 'API地址不能为空'
                })
            if not api_key:
                return Response({
                    'result': 'API Key不能为空'
                })
            if photo:
                remove_old_photo(character.photo)
                character.photo = photo
            if background_image:
                remove_old_photo(character.background_image)
                character.background_image = background_image
            character.name = name
            character.profile = profile
            character.persona = persona
            character.model_name = model_name
            character.api_base = api_base
            character.api_key = api_key
            character.update_time = now()
            character.save()
            return Response({
                'result': 'success',
            })
        except:
            return Response({
                'result': '系统异常，请稍后重试'
            })
