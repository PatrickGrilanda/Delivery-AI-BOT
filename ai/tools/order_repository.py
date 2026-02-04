from orders.models import Order


class OrderRepositoryTool:
    def fetch_order(self, order_id: int) -> Order:
        return Order.objects.select_related("customer").prefetch_related("items", "events").get(pk=order_id)
