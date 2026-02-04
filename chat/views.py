import traceback
from rest_framework.response import Response
from rest_framework.views import APIView

from chat.serializers import ChatRequestSerializer
from chat.services import process_chat_message


class ChatView(APIView):
    def post(self, request):
        print(f"[CHAT VIEW] Received request: {request.data}")

        serializer = ChatRequestSerializer(data=request.data)
        if not serializer.is_valid():
            print(f"[CHAT VIEW] Validation error: {serializer.errors}")
            return Response({
                "response": "Dados inválidos na requisição.",
                "errors": serializer.errors
            }, status=400)

        message = serializer.validated_data["message"]
        history = serializer.validated_data.get("history", [])

        print(f"[CHAT VIEW] Message: {message[:100] if message else 'None'}")
        print(f"[CHAT VIEW] History length: {len(history)}")

        try:
            result = process_chat_message(message, history)
            print(f"[CHAT VIEW] Success! Response length: {len(result.get('response', ''))}")
            return Response(result)
        except Exception as e:
            # Log do erro para debug
            print(f"[CHAT VIEW ERROR] {type(e).__name__}: {e}")
            traceback.print_exc()
            return Response({
                "response": "Desculpe, ocorreu um erro ao processar sua mensagem. Por favor, tente novamente.",
                "order_id": None,
                "error": str(e)  # Remove em produção
            }, status=500)
