from app import create_app


class AcceptanceLibrary:
    ROBOT_LIBRARY_SCOPE = "SUITE"

    def __init__(self):
        self.client = create_app().test_client()
        self.warehouse_ids = {}
        self.next_warehouse_id = 1

    def create_warehouse(self, name, capacity):
        response = self.client.post(
            "/warehouses",
            data={"name": name, "capacity": capacity},
            follow_redirects=True,
        )
        page = response.get_data(as_text=True)
        if f"Warehouse {name} created." in page:
            self.warehouse_ids[name] = self.next_warehouse_id
            self.next_warehouse_id += 1
        return page

    def view_warehouses(self):
        return self.client.get("/").get_data(as_text=True)

    def add_items(self, name, amount):
        warehouse_id = self.warehouse_ids[name]
        response = self.client.post(
            f"/warehouses/{warehouse_id}/add",
            data={"amount": amount},
            follow_redirects=True,
        )
        return response.get_data(as_text=True)

    def remove_items(self, name, amount):
        warehouse_id = self.warehouse_ids[name]
        response = self.client.post(
            f"/warehouses/{warehouse_id}/remove",
            data={"amount": amount},
            follow_redirects=True,
        )
        return response.get_data(as_text=True)
