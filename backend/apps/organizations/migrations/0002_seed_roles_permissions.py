from django.db import migrations

PERMISSIONS = {
    "products.view": "View products",
    "products.create": "Create products",
    "products.update": "Update products",
    "products.archive": "Archive products",
    "inventory.view": "View inventory",
    "inventory.adjust": "Adjust stock",
    "inventory.transfer": "Transfer stock",
    "suppliers.view": "View suppliers",
    "suppliers.create": "Create suppliers",
    "suppliers.update": "Update suppliers",
    "requisitions.view": "View requisitions",
    "requisitions.create": "Create requisitions",
    "requisitions.approve": "Approve requisitions",
    "purchase_orders.view": "View purchase orders",
    "purchase_orders.create": "Create purchase orders",
    "purchase_orders.approve": "Approve purchase orders",
    "purchase_orders.receive": "Receive goods",
    "invoices.view": "View invoices",
    "invoices.create": "Create invoices",
    "payments.create": "Record payments",
    "reports.view": "View reports",
    "audit.view": "View audit logs",
    "members.manage": "Manage members and invitations",
    "settings.manage": "Manage organization settings",
}

ROLES = [
    ("owner", "Owner", []),
    (
        "administrator",
        "Administrator",
        list(PERMISSIONS.keys()),
    ),
    (
        "inventory_manager",
        "Inventory Manager",
        [
            "products.view",
            "products.create",
            "products.update",
            "products.archive",
            "inventory.view",
            "inventory.adjust",
            "inventory.transfer",
            "suppliers.view",
            "reports.view",
        ],
    ),
    (
        "procurement_manager",
        "Procurement Manager",
        [
            "products.view",
            "inventory.view",
            "suppliers.view",
            "suppliers.create",
            "suppliers.update",
            "requisitions.view",
            "requisitions.create",
            "requisitions.approve",
            "purchase_orders.view",
            "purchase_orders.create",
            "purchase_orders.approve",
            "purchase_orders.receive",
            "reports.view",
        ],
    ),
    (
        "warehouse_manager",
        "Warehouse Manager",
        [
            "products.view",
            "inventory.view",
            "inventory.adjust",
            "inventory.transfer",
            "purchase_orders.view",
            "purchase_orders.receive",
        ],
    ),
    (
        "accountant",
        "Accountant",
        [
            "purchase_orders.view",
            "invoices.view",
            "invoices.create",
            "payments.create",
            "reports.view",
        ],
    ),
    (
        "employee",
        "Employee",
        ["products.view", "inventory.view", "requisitions.view", "requisitions.create"],
    ),
    ("viewer", "Viewer", ["products.view", "inventory.view", "reports.view"]),
]


def seed(apps, schema_editor):
    Permission = apps.get_model("organizations", "Permission")
    Role = apps.get_model("organizations", "Role")

    permission_objects = {}
    for codename, description in PERMISSIONS.items():
        obj, _ = Permission.objects.get_or_create(
            codename=codename, defaults={"description": description}
        )
        permission_objects[codename] = obj

    for codename, name, codenames in ROLES:
        role, _ = Role.objects.get_or_create(
            codename=codename,
            organization=None,
            defaults={"name": name, "is_system": True},
        )
        for perm_codename in codenames:
            role.permissions.add(permission_objects[perm_codename])


def unseed(apps, schema_editor):
    Role = apps.get_model("organizations", "Role")
    Permission = apps.get_model("organizations", "Permission")
    Role.objects.filter(organization=None, is_system=True).delete()
    Permission.objects.filter(codename__in=PERMISSIONS.keys()).delete()


class Migration(migrations.Migration):
    dependencies = [("organizations", "0001_initial")]

    operations = [migrations.RunPython(seed, unseed)]
