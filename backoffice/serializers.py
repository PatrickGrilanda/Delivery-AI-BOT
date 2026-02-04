from rest_framework import serializers

from backoffice.models import AIConfig


class AIConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIConfig
        fields = ["id", "chat_model", "flow_model", "updated_at"]
        read_only_fields = ["id", "updated_at"]
