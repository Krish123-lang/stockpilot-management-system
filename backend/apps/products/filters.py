import django_filters

from .models import Product


class ProductFilter(django_filters.FilterSet):
    category = django_filters.CharFilter(field_name="category_id")
    brand = django_filters.CharFilter(field_name="brand_id")
    status = django_filters.CharFilter(field_name="status")

    class Meta:
        model = Product
        fields = ["status"]
