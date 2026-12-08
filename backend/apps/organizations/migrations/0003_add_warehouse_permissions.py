from django.db import migrations

NEW_PERMISSIONS = {
    "warehouses.view": "View warehouses",
    "warehouses.create": "Create warehouses",
    "warehouses.update": "Update warehouses",
}

ROLE_PERMISSIONS = {
    "administrator": list(NEW_PERMISSIONS.keys()),
    "inventory_manager": list(NEW_PERMISSIONS.keys()),
    "procurement_manager": ["warehouses.view"],
    "warehouse_manager": list(NEW_PERMISSIONS.keys()),
    "employee": ["warehouses.view"],
    "viewer": ["warehouses.view"],
}


def add_permissions(apps, schema_editor):
    Permission = apps.get_model("organizations", "Permission")
    Role = apps.get_model("organizations", "Role")
    permissions = {}
    for codename, description in NEW_PERMISSIONS.items():
        obj, _ = Permission.objects.get_or_create(
            codename=codename, defaults={"description": description}
        )
        permissions[codename] = obj
    for codename, codenames in ROLE_PERMISSIONS.items():
        role = Role.objects.filter(codename=codename, organization=None).first()
        if role:
            for perm in codenames:
                role.permissions.add(permissions[perm])


def remove_permissions(apps, schema_editor):
    Permission = apps.get_model("organizations", "Permission")
    Permission.objects.filter(codename__in=NEW_PERMISSIONS.keys()).delete()


class Migration(migrations.Migration):
    dependencies = [("organizations", "0002_seed_roles_permissions")]

    operations = [migrations.RunPython(add_permissions, remove_permissions)]
