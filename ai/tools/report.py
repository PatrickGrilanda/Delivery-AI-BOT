from datetime import date

from django.db.models import Count

from orders.models import Order, OrderEvent


class ReportTool:
    def build_daily_report(self, target_date: date) -> dict:
        orders = Order.objects.filter(created_at__date=target_date)
        events = OrderEvent.objects.filter(created_at__date=target_date)
        return {
            "date": target_date.isoformat(),
            "orders_total": orders.count(),
            "events_total": events.count(),
            "by_status": list(orders.values("status").annotate(count=Count("id"))),
        }
