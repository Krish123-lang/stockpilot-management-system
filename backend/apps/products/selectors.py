from .models import Brand, Category, Product, ProductVariant


def categories_for_organization(organization):
    return (
        Category.objects.filter(organization=organization)
        .select_related("parent")
        .order_by("name")
    )


def brands_for_organization(organization):
    return Brand.objects.filter(organization=organization).order_by("name")


def products_for_organization(organization):
    return (
        Product.objects.filter(organization=organization)
        .select_related("category", "brand")
        .prefetch_related("variants")
        .order_by("created_at")
    )


def variants_for_organization(organization):
    return (
        ProductVariant.objects.filter(organization=organization)
        .select_related("product")
        .order_by("sku")
    )
