from django.db import models


class AIConfig(models.Model):
    chat_model = models.CharField(max_length=120)
    flow_model = models.CharField(max_length=120)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"Chat: {self.chat_model} | Flow: {self.flow_model}"
