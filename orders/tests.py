from rest_framework.test import APITestCase

from core.models import Customer, Product
from orders.models import Order


class OrderTotalTest(APITestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            name="Cliente",
            email="cliente@test.com",
        )
        self.product = Product.objects.create(
            name="Produto",
            short_description="Desc",
            price=10,
        )

    def test_order_total_calculation(self):
        response = self.client.post(
            "/orders",
            {
                "customer": self.customer.id,
                "items": [{"product_id": self.product.id, "quantity": 3}],
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        order = Order.objects.get(pk=response.data["id"])
        self.assertEqual(float(order.total), 30.0)

    def test_order_event_endpoint(self):
        order = Order.objects.create(customer=self.customer)
        response = self.client.post(
            "/events/order",
            {"order_id": order.id, "event_type": "created", "metadata": {}},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("flow_result", response.data)
