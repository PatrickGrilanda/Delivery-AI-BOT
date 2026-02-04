from rest_framework.response import Response
from rest_framework.views import APIView

from backoffice.serializers import AIConfigSerializer
from backoffice.services import get_or_create_ai_config


class AIConfigView(APIView):
    def get(self, request):
        config = get_or_create_ai_config()
        serializer = AIConfigSerializer(config)
        return Response(serializer.data)

    def post(self, request):
        config = get_or_create_ai_config()
        serializer = AIConfigSerializer(config, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
