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
    if not name or capacity is None:
        flash("Enter a warehouse name and a non-negative capacity.")
        return redirect(url_for("warehouse.index"))

    warehouse_id = current_app.extensions["next_warehouse_id"]
    warehouses = current_app.extensions["warehouses"]
    warehouses[warehouse_id] = (name, Varasto(capacity))
    current_app.extensions["next_warehouse_id"] += 1
    flash(f"Warehouse {name} created.")
    return redirect(url_for("warehouse.index"))


@warehouse_pages.post("/warehouses/<int:warehouse_id>/<operation>")
def update_warehouse(warehouse_id, operation):
    warehouse = _get_warehouse(warehouse_id, operation)
    amount = _non_negative_number(request.form.get("amount", ""))
    if amount is None:
        flash("Enter a non-negative amount.")
        return redirect(url_for("warehouse.index"))

    _change_balance(warehouse, operation, amount)
    flash("Warehouse balance updated.")
    return redirect(url_for("warehouse.index"))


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
