"""Live end-to-end smoke test against a running Docker stack.

Run: python scripts/smoke_test.py
"""
import json
import time
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8000"
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def call(method, path, payload=None, token=None, org=None):
    data = json.dumps(payload).encode() if payload is not None else None
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    if org:
        headers["X-Organization-Id"] = org
    request = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with opener.open(request) as response:
            return response.status, json.loads(response.read() or b"{}")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode()


def main():
    email = "demo@example.com"
    password = "Str0ngPass!123"

    status, _ = call("POST", "/api/v1/auth/register", {"email": email, "password": password})
    print("register:", status)

    status, body = call("POST", "/api/v1/auth/login", {"email": email, "password": password})
    print("login:", status)
    token = body["access"]

    status, body = call("GET", "/api/v1/organizations", token=token)
    if body:
        org = body[0]["id"]
        print("organization: existing", org)
    else:
        status, body = call("POST", "/api/v1/organizations", {"name": "Demo Org"}, token)
        print("organization:", status)
        org = body["id"]

    status, body = call("GET", "/api/v1/categories", token=token, org=org)
    existing_category = next((c for c in body.get("results", []) if c["code"] == "ELEC"), None)
    if existing_category:
        category = existing_category["id"]
        print("category: existing")
    else:
        status, body = call("POST", "/api/v1/categories", {"name": "Electronics", "code": "ELEC"}, token, org)
        print("category:", status)
        category = body["id"]

    status, body = call(
        "POST",
        "/api/v1/products",
        {
            "name": "Laptop",
            "category": category,
            "variants": [{"name": "16GB", "cost_price": "500.00", "selling_price": "750.00"}],
        },
        token,
        org,
    )
    print("product:", status, [variant["sku"] for variant in body.get("variants", [])])
    variant = body["variants"][0]["id"]

    status, body = call("GET", "/api/v1/warehouses", token=token, org=org)
    existing_warehouse = next((w for w in body.get("results", []) if w["code"] == "MAIN"), None)
    if existing_warehouse:
        print("warehouse: existing")
        warehouse = existing_warehouse["id"]
        location = existing_warehouse["locations"][0]["id"]
    else:
        status, body = call(
            "POST",
            "/api/v1/warehouses",
            {"name": "Main", "code": "MAIN", "city": "Lagos"},
            token,
            org,
        )
        print("warehouse:", status, "locations:", len(body.get("locations", [])))
        warehouse = body["id"]
        location = body["locations"][0]["id"]

    status, body = call("GET", "/api/v1/suppliers", token=token, org=org)
    existing_supplier = next((s for s in body.get("results", []) if s["code"] == "ACME"), None)
    if existing_supplier:
        print("supplier: existing")
        supplier = existing_supplier["id"]
    else:
        status, body = call(
            "POST",
            "/api/v1/suppliers",
            {
                "name": "Acme Supplies",
                "code": "ACME",
                "email": "sales@acme.test",
                "payment_terms_days": "30",
                "lead_time_days": "7",
            },
            token,
            org,
        )
        print("supplier:", status)
        supplier = body["id"]

    status, body = call(
        "POST",
        "/api/v1/inventory/receipts",
        {
            "variant": variant,
            "warehouse": warehouse,
            "location": location,
            "quantity": "25",
            "unit_cost": "500.00",
            "idempotency_key": f"smoke-receipt-{int(time.time())}",
        },
        token,
        org,
    )
    print("receipt:", status)

    status, body = call(
        "POST",
        "/api/v1/inventory/issues",
        {
            "variant": variant,
            "warehouse": warehouse,
            "location": location,
            "quantity": "5",
        },
        token,
        org,
    )
    print("issue:", status)

    status, body = call("GET", "/api/v1/inventory", token=token, org=org)
    balance = body["results"][0]
    print("balance:", status, "on_hand:", balance["on_hand"], "available:", balance["available"])

    status, body = call("GET", "/api/v1/inventory/movements", token=token, org=org)
    print("movements:", status, "count:", body["count"])

    status, body = call(
        "POST",
        "/api/v1/requisitions",
        {
            "warehouse": warehouse,
            "justification": "Smoke restock",
            "items": [{"variant": variant, "quantity": "5"}],
        },
        token,
        org,
    )
    print("requisition:", status)
    requisition = body["id"]

    status, body = call(
        "POST",
        f"/api/v1/requisitions/{requisition}/submit",
        token=token,
        org=org,
    )
    print("requisition submit:", status)

    status, body = call(
        "POST",
        "/api/v1/purchase-orders",
        {
            "supplier": supplier,
            "warehouse": warehouse,
            "order_date": "2026-12-08",
            "items": [
                {
                    "variant": variant,
                    "ordered_quantity": "10",
                    "unit_cost": "500.00",
                }
            ],
        },
        token,
        org,
    )
    print("purchase order:", status)
    order = body["id"]
    po_item = body["items"][0]["id"]

    status, body = call(
        "POST",
        f"/api/v1/purchase-orders/{order}/submit",
        token=token,
        org=org,
    )
    print("purchase order submit:", status)

    status, body = call(
        "POST",
        "/api/v1/supplier-invoices",
        {
            "supplier": supplier,
            "purchase_order": order,
            "invoice_date": "2026-12-08",
            "items": [
                {
                    "po_item": po_item,
                    "description": "Laptops",
                    "quantity": "2",
                    "unit_price": "500.00",
                }
            ],
        },
        token,
        org,
    )
    print("invoice:", status)
    invoice = body.get("id")

    if invoice:
        status, body = call(
            "POST",
            "/api/v1/payments",
            {
                "invoice": invoice,
                "amount": "100.00",
                "payment_date": "2026-12-09",
                "method": "bank_transfer",
                "idempotency_key": f"smoke-pay-{int(time.time())}",
            },
            token,
            org,
        )
        print("payment:", status)

    status, body = call(
        "POST", "/api/v1/inventory/reorder-suggestions/refresh", token=token, org=org
    )
    print("reorder refresh:", status)

    status, body = call("GET", "/api/v1/inventory/alerts", token=token, org=org)
    print("stock alerts:", status, "count:", len(body))

    status, body = call(
        "GET", "/api/v1/inventory/reorder-suggestions", token=token, org=org
    )
    print("reorder suggestions:", status, "count:", body.get("count"))

    status, body = call("GET", "/api/v1/notifications", token=token, org=org)
    print("notifications:", status, "count:", body.get("count"))

    status, body = call("GET", "/api/v1/reports", token=token, org=org)
    print("reports:", status, "count:", len(body))

    status, body = call(
        "GET", "/api/v1/reports/view?report=stock_valuation", token=token, org=org
    )
    print("valuation report:", status, "count:", body.get("count"))

    status, body = call("GET", "/api/v1/reports/dashboard", token=token, org=org)
    print("dashboard:", status, "products:", body.get("total_products"))

    status, body = call("GET", "/api/v1/products", token=token, org=org)
    print("product list:", status, "count:", body.get("count"))


if __name__ == "__main__":
    main()
