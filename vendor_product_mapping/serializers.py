from rest_framework import serializers
from .models import VendorProductMapping
from vendor.models import Vendor
from product.models import Product


class VendorProductMappingSerializer(serializers.ModelSerializer):
    # Readable nested fields (read-only)
    vendor_name = serializers.CharField(source='vendor.name', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = VendorProductMapping
        fields = [
            'id', 'vendor', 'vendor_name', 'product', 'product_name',
            'primary_mapping', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate_vendor(self, value):
        if not Vendor.objects.filter(pk=value.pk, is_active=True).exists():
            raise serializers.ValidationError("Vendor not found or inactive.")
        return value

    def validate_product(self, value):
        if not Product.objects.filter(pk=value.pk, is_active=True).exists():
            raise serializers.ValidationError("Product not found or inactive.")
        return value

    def validate(self, data):
        instance = self.instance
        vendor = data.get('vendor', getattr(instance, 'vendor', None))
        product = data.get('product', getattr(instance, 'product', None))
        primary_mapping = data.get('primary_mapping', getattr(instance, 'primary_mapping', False))

        # Duplicate mapping check
        qs = VendorProductMapping.objects.filter(vendor=vendor, product=product)
        if instance:
            qs = qs.exclude(pk=instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                "A mapping between this vendor and product already exists."
            )

        # Single primary mapping per vendor
        if primary_mapping:
            primary_qs = VendorProductMapping.objects.filter(
                vendor=vendor, primary_mapping=True, is_active=True
            )
            if instance:
                primary_qs = primary_qs.exclude(pk=instance.pk)
            if primary_qs.exists():
                raise serializers.ValidationError(
                    "This vendor already has a primary product mapping. "
                    "Only one primary mapping is allowed per vendor."
                )

        return data
