from decimal import Decimal

from django.db import transaction
from django.utils.text import slugify

from .models import ProductVariant


def generate_sku(organization, product, variant_name):
    base = slugify(f"{product.name} {variant_name}").upper().replace("-", "")[:20]
    base = base or "SKU"
    candidate = base
    counter = 1
    while ProductVariant.objects.filter(
        organization=organization, sku=candidate
    ).exists():
        candidate = f"{base}{counter}"
        counter += 1
    return candidate


def create_product(organization, *, category, name, variants, brand=None, **extra):
    from .models import Product

    with transaction.atomic():
        product = Product.objects.create(
            organization=organization,
            category=category,
            brand=brand,
            name=name,
            **extra,
        )
        for index, variant_data in enumerate(variants, start=1):
            data = dict(variant_data)
            variant_name = data.pop("name", f"Variant {index}")
            data.setdefault("cost_price", Decimal("0"))
            data.setdefault("selling_price", Decimal("0"))
            ProductVariant.objects.create(
                organization=organization,
                product=product,
                name=variant_name,
                sku=generate_sku(organization, product, variant_name),
                **data,
            )
    return product


def archive_product(product):
    product.status = product.STATUS_ARCHIVED
    product.save(update_fields=["status", "updated_at"])
    product.variants.update(is_active=False)
    return product
