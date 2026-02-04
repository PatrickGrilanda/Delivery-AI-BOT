from rest_framework import serializers


class ChatMessageSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=["user", "assistant"])
    content = serializers.CharField()


class ChatRequestSerializer(serializers.Serializer):
    message = serializers.CharField()
    history = ChatMessageSerializer(many=True, required=False, default=list)
    customer_id = serializers.IntegerField(required=False, allow_null=True)
    channel = serializers.CharField(required=False, default="web")
