from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from web.models.friend import Message
from web.views.serializers import MessageHistoryQuerySerializer, first_error_message
from web.views.utils.api_response import (
    error_response,
    internal_error_response,
    new_request_id,
    success_response,
)


class GetHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        request_id = new_request_id()
        serializer = MessageHistoryQuerySerializer(data=request.query_params)
        if not serializer.is_valid():
            return error_response(
                error_code='INVALID_PARAMS',
                message=first_error_message(serializer.errors) or '请求参数格式错误',
                request_id=request_id,
            )

        friend_id = serializer.validated_data['friend_id']
        last_message_id = serializer.validated_data['last_message_id']
        try:
            queryset = Message.objects.filter(friend_id=friend_id, friend__me__user=request.user)
            if last_message_id > 0:
                queryset = queryset.filter(pk__lt=last_message_id)
            messages_raw = queryset.order_by('-id')[:10]
            messages = []
            for m in messages_raw:
                messages.append({
                    'id': m.id,
                    'user_message': m.user_message,
                    'output': m.output,
                })
            return success_response(
                data={'messages': messages},
                request_id=request_id,
            )
        except Exception:
            return internal_error_response(request_id=request_id)
