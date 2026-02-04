"""
Views do Chat.
"""
import logging
from rest_framework.response import Response
from rest_framework.views import APIView

from chat.serializers import ChatRequestSerializer
from container import get_container

logger = logging.getLogger(__name__)


class ChatView(APIView):
    """API endpoint para chat com IA."""

    def post(self, request):
        logger.debug(f"Chat request recebido: {request.data}")

        serializer = ChatRequestSerializer(data=request.data)
        if not serializer.is_valid():
            logger.warning(f"Validação falhou: {serializer.errors}")
            return Response({
                "response": "Dados inválidos na requisição.",
                "errors": serializer.errors
            }, status=400)

        message = serializer.validated_data["message"]
        history = serializer.validated_data.get("history", [])

        logger.info(f"Processando mensagem: {message[:100] if message else 'None'}")

        try:
            container = get_container()
            chat_service = container.chat_service()

            result = chat_service.process_message(message, history)

            logger.info(f"Resposta gerada: {len(result.message)} chars")

            return Response({
                "response": result.message,
                "order_id": result.order_id,
            })

        except Exception as e:
            logger.exception(f"Erro ao processar chat: {e}")
            return Response({
                "response": "Desculpe, ocorreu um erro ao processar sua mensagem. Por favor, tente novamente.",
                "order_id": None,
            }, status=500)
