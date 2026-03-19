from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from web.views.utils.api_response import new_request_id, success_response


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        request_id = new_request_id()
        response = success_response(request_id=request_id)
        response.delete_cookie('refresh_token')
        return response
