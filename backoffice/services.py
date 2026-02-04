from django.conf import settings

from backoffice.models import AIConfig


def get_or_create_ai_config() -> AIConfig:
    config = AIConfig.objects.order_by("-updated_at").first()
    if config:
        return config
    return AIConfig.objects.create(
        chat_model=settings.DEFAULT_CHAT_MODEL,
        flow_model=settings.DEFAULT_FLOW_MODEL,
    )
