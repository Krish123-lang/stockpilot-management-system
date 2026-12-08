"""Live end-to-end smoke test against a running Docker stack.

Run: python scripts/smoke_test.py
"""
import json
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

    status, body = call("POST", "/api/v1/organizations", {"name": "Demo Org"}, token)
    print("organization:", status)
    org = body["id"]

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

    status, body = call(
        "POST",
        "/api/v1/warehouses",
        {"name": "Main", "code": "MAIN", "city": "Lagos"},
        token,
        org,
    )
    print("warehouse:", status, "locations:", len(body.get("locations", [])))

    status, body = call("GET", "/api/v1/products", token=token, org=org)
    print("product list:", status, "count:", body.get("count"))


if __name__ == "__main__":
    main()
