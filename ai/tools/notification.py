from orders.models import ActionLog, Order


class NotificationTool:
    def notify(self, order: Order, action_type: str, message: str) -> ActionLog:
        return ActionLog.objects.create(order=order, action_type=action_type, message=message)
