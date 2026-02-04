from rest_framework import serializers


class WorkflowRunSerializer(serializers.Serializer):
    order_id = serializers.IntegerField()
    event_type = serializers.CharField()


class CrewRunSerializer(serializers.Serializer):
    order_id = serializers.IntegerField(required=False)
    crew_type = serializers.ChoiceField(
        choices=["monitoring", "reporting"],
        default="monitoring",
    )
