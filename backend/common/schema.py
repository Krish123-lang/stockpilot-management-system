from drf_spectacular.extensions import OpenApiAuthenticationExtension


class TenantJWTScheme(OpenApiAuthenticationExtension):
    target_class = "common.authentication.TenantJWTAuthentication"
    name = "bearerAuth"

    def get_security_definition(self, auto_schema):
        return {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}


def add_organization_header(result, generator, request, public):
    """Document the tenant header on every API operation."""
    for path_item in result.get("paths", {}).values():
        for method, operation in path_item.items():
            if method.lower() not in {"get", "post", "put", "patch", "delete"}:
                continue
            parameters = operation.setdefault("parameters", [])
            if not any(p.get("name") == "X-Organization-Id" for p in parameters):
                parameters.append(
                    {
                        "name": "X-Organization-Id",
                        "in": "header",
                        "required": False,
                        "description": "Active organization UUID, validated against the user's memberships.",
                        "schema": {"type": "string", "format": "uuid"},
                    }
                )
    return result
