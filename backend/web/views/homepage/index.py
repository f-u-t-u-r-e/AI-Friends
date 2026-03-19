from django.db.models import Q
from rest_framework.views import APIView

from web.models.character import Character
from web.views.serializers import HomepageQuerySerializer, first_error_message
from web.views.utils.api_response import (
    error_response,
    internal_error_response,
    new_request_id,
    success_response,
)


class HomepageIndexView(APIView):
    def get(self, request):
        request_id = new_request_id()
        serializer = HomepageQuerySerializer(data=request.query_params)
        if not serializer.is_valid():
            return error_response(
                error_code='INVALID_PARAMS',
                message=first_error_message(serializer.errors) or '请求参数格式错误',
                request_id=request_id,
            )

        items_count = serializer.validated_data['items_count']
        search_query = serializer.validated_data.get('search_query', '')
        try:
            if search_query:
                queryset = Character.objects.filter(
                    Q(name__icontains=search_query)
                    | Q(profile__icontains=search_query)
                    | Q(persona__icontains=search_query)
                )
            else:
                queryset = Character.objects.all()

            characters_raw = queryset.select_related('author__user').order_by('-id')[items_count: items_count + 20]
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
        except Exception:
            return internal_error_response(request_id=request_id)

        return success_response(
            data={'characters': characters},
            request_id=request_id,
        )
