from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from web.models.friend import Message
from web.views.utils.api_response import (
    error_response,
    new_request_id,
    success_response,
)


class GetHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        request_id = new_request_id()
        try:
            last_message_id = int(request.query_params.get('last_message_id', 0))
            friend_id = int(request.query_params.get('friend_id', 0))
            if friend_id <= 0:
                return error_response(
                    error_code='INVALID_PARAMS',
                    message='friend_id参数不合法',
                    request_id=request_id,
                )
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
        except ValueError:
            return error_response(
                error_code='INVALID_PARAMS',
                message='请求参数格式错误',
                request_id=request_id,
            )
        except Exception:
            return error_response(
                error_code='INTERNAL_ERROR',
                message='系统异常，请稍后重试',
                request_id=request_id,
                status=500,
            )
