import unittest

from app import create_app


class TestWarehouseWebApp(unittest.TestCase):
    def setUp(self):
        self.client = create_app().test_client()

    def test_create_and_view_multiple_warehouses(self):
        self.client.post("/warehouses", data={"name": "Apples", "capacity": "10"})
        response = self.client.post(
            "/warehouses", data={"name": "Oranges", "capacity": "20"}
        )

        self.assertEqual(response.status_code, 302)
        page = self.client.get("/")
        self.assertIn(b"Apples", page.data)
        self.assertIn(b"Oranges", page.data)
        self.assertIn(b"10.0", page.data)
        self.assertIn(b"20.0", page.data)
        self.assertIn(b"0.0", page.data)

    def test_add_and_remove_items_respect_capacity_and_balance(self):
        self.client.post("/warehouses", data={"name": "Apples", "capacity": "10"})

        self.client.post("/warehouses/1/add", data={"amount": "8"})
        page = self.client.get("/")
        self.assertIn(b"<td>8.0</td>", page.data)

        self.client.post("/warehouses/1/add", data={"amount": "5"})
        page = self.client.get("/")
        self.assertIn(b"<td>10.0</td>", page.data)
        self.assertIn(
            b"Only 2 items could be added; warehouse capacity reached.", page.data
        )

        self.client.post("/warehouses/1/remove", data={"amount": "20"})
        page = self.client.get("/")
        self.assertIn(b"<td>0.0</td>", page.data)
        self.assertIn(
            b"Only 10 items could be removed; warehouse is now empty.", page.data
        )

    def test_invalid_creation_and_negative_adjustments_do_not_change_balance(self):
        self.client.post("/warehouses", data={"name": "", "capacity": "10"})
        self.client.post("/warehouses", data={"name": "Apples", "capacity": "10"})

        self.client.post("/warehouses/1/add", data={"amount": "-2"})
        page = self.client.get("/")
        self.assertIn(b"Apples", page.data)
        self.assertIn(b"Enter a non-negative amount.", page.data)
        self.assertIn(b"<td>0</td>", page.data)

    def test_capacity_must_be_positive_and_full_warehouse_rejects_addition(self):
        page = self.client.post(
            "/warehouses",
            data={"name": "Apples", "capacity": "0"},
            follow_redirects=True,
        )
        self.assertIn(b"Warehouse capacity must be greater than zero.", page.data)
        self.assertNotIn(b"Apples", page.data)
        page = self.client.post(
            "/warehouses",
            data={"name": "Apples", "capacity": "-1"},
            follow_redirects=True,
        )
        self.assertIn(b"Warehouse capacity must be greater than zero.", page.data)
        self.assertNotIn(b"Apples", page.data)

        page = self.client.post(
            "/warehouses",
            data={"name": "Apples", "capacity": "10"},
            follow_redirects=True,
        )
        self.assertIn(b"Warehouse Apples created.", page.data)
        self.assertIn(b"<td>0</td>", page.data)

        page = self.client.post(
            "/warehouses/1/add", data={"amount": "15"}, follow_redirects=True
        )
        self.assertIn(
            b"Only 10 items could be added; warehouse capacity reached.", page.data
        )
        self.assertIn(b"<td>10.0</td>", page.data)
        page = self.client.post(
            "/warehouses/1/add", data={"amount": "1"}, follow_redirects=True
        )
        self.assertIn(b"Cannot add items: the warehouse is full.", page.data)
        self.assertIn(b"<td>10.0</td>", page.data)
        self.assertNotIn(b"<td>15.0</td>", page.data)

    def test_adding_to_full_warehouse_shows_feedback_and_keeps_balance(self):
        self.client.post("/warehouses", data={"name": "Full", "capacity": "2"})
        page = self.client.post(
            "/warehouses/1/add", data={"amount": "2"}, follow_redirects=True
        )
        self.assertIn(b"Warehouse balance updated.", page.data)
        self.assertIn(b"<td>2.0</td>", page.data)

        page = self.client.post(
            "/warehouses/1/add", data={"amount": "1"}, follow_redirects=True
        )

        self.assertIn(b"Cannot add items: the warehouse is full.", page.data)
        self.assertIn(b"<td>2.0</td>", page.data)

    def test_partial_addition_reports_added_amount_and_balance(self):
        self.client.post("/warehouses", data={"name": "Almost full", "capacity": "2"})

        page = self.client.post(
            "/warehouses/1/add", data={"amount": "3"}, follow_redirects=True
        )

        self.assertIn(
            b"Only 2 items could be added; warehouse capacity reached.", page.data
        )
        self.assertIn(b"<td>2.0</td>", page.data)

    def test_removing_from_empty_warehouse_shows_feedback_and_keeps_balance(self):
        self.client.post("/warehouses", data={"name": "Empty", "capacity": "2"})

        page = self.client.post(
            "/warehouses/1/remove", data={"amount": "1"}, follow_redirects=True
        )

        self.assertIn(b"Cannot remove items: the warehouse is empty.", page.data)
        self.assertIn(b"<td>0.0</td>", page.data)

    def test_partial_removal_reports_removed_amount_and_balance(self):
        self.client.post("/warehouses", data={"name": "Some items", "capacity": "4"})
        self.client.post("/warehouses/1/add", data={"amount": "2"})

        page = self.client.post(
            "/warehouses/1/remove", data={"amount": "3"}, follow_redirects=True
        )

        self.assertIn(
            b"Only 2 items could be removed; warehouse is now empty.", page.data
        )
        self.assertIn(b"<td>0.0</td>", page.data)


if __name__ == "__main__":
    unittest.main()
