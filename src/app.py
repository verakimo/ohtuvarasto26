import math
import secrets

from flask import (
    Blueprint,
    Flask,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from varasto import Varasto

warehouse_pages = Blueprint("warehouse", __name__)


def create_app():
    application = Flask(__name__)
    application.secret_key = secrets.token_hex(32)
    application.extensions["warehouses"] = {}
    application.extensions["next_warehouse_id"] = 1
    application.register_blueprint(warehouse_pages)
    return application


def _non_negative_number(value):
    try:
        number = float(value)
    except ValueError:
        return None
    return number if math.isfinite(number) and number >= 0 else None


@warehouse_pages.get("/")
def index():
    warehouses = current_app.extensions["warehouses"]
    return render_template("index.html", warehouses=warehouses.items())


@warehouse_pages.post("/warehouses")
def create_warehouse():
    name = request.form.get("name", "").strip()
    capacity = _non_negative_number(request.form.get("capacity", ""))
    if not name:
        flash("Enter a warehouse name and a non-negative capacity.")
        return redirect(url_for("warehouse.index"))
    if capacity is None or capacity <= 0:
        flash("Warehouse capacity must be greater than zero.")
        return redirect(url_for("warehouse.index"))

    _store_warehouse(name, capacity)
    flash(f"Warehouse {name} created.")
    return redirect(url_for("warehouse.index"))


def _store_warehouse(name, capacity):
    warehouse_id = current_app.extensions["next_warehouse_id"]
    warehouses = current_app.extensions["warehouses"]
    warehouses[warehouse_id] = (name, Varasto(capacity))
    current_app.extensions["next_warehouse_id"] += 1


@warehouse_pages.post("/warehouses/<int:warehouse_id>/<operation>")
def update_warehouse(warehouse_id, operation):
    warehouse = _get_warehouse(warehouse_id, operation)
    amount = _non_negative_number(request.form.get("amount", ""))
    if amount is None:
        return _invalid_amount_response()

    previous_balance = warehouse.saldo
    _change_balance(warehouse, operation, amount)
    _flash_update_result(warehouse, operation, amount, previous_balance)
    return redirect(url_for("warehouse.index"))


def _invalid_amount_response():
    flash("Enter a non-negative amount.")
    return redirect(url_for("warehouse.index"))


def _flash_update_result(warehouse, operation, amount, previous_balance):
    if operation == "add":
        _flash_add_result(warehouse, amount, previous_balance)
        return
    _flash_remove_result(amount, previous_balance)


def _flash_add_result(warehouse, amount, previous_balance):
    if previous_balance == warehouse.tilavuus:
        flash("Cannot add items: the warehouse is full.")
    elif amount > warehouse.tilavuus - previous_balance:
        _flash_partial_addition(warehouse, previous_balance)
    elif amount == 0:
        flash("No items were added.")
    else:
        flash("Warehouse balance updated.")


def _flash_partial_addition(warehouse, previous_balance):
    added = warehouse.saldo - previous_balance
    item_label = "item" if added == 1 else "items"
    flash(
        f"Only {added:g} {item_label} could be added; "
        "warehouse capacity reached."
    )


def _flash_remove_result(amount, previous_balance):
    if previous_balance == 0:
        flash("Cannot remove items: the warehouse is empty.")
    elif amount > previous_balance:
        item_label = "item" if previous_balance == 1 else "items"
        flash(
            f"Only {previous_balance:g} {item_label} could be removed; "
            "warehouse is now empty."
        )
    elif amount == 0:
        flash("No items were removed.")
    else:
        flash("Warehouse balance updated.")


def _get_warehouse(warehouse_id, operation):
    warehouses = current_app.extensions["warehouses"]
    if warehouse_id not in warehouses or operation not in ("add", "remove"):
        abort(404)
    return warehouses[warehouse_id][1]


def _change_balance(warehouse, operation, amount):
    if operation == "add":
        warehouse.lisaa_varastoon(amount)
    else:
        warehouse.ota_varastosta(amount)


app = create_app()


if __name__ == "__main__":
    app.run()
