from rest_framework import serializers
from .models import ProductCourseMapping
from product.models import Product
from course.models import Course


class ProductCourseMappingSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    course_name = serializers.CharField(source='course.name', read_only=True)

    class Meta:
        model = ProductCourseMapping
        fields = [
            'id', 'product', 'product_name', 'course', 'course_name',
            'primary_mapping', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate_product(self, value):
        if not Product.objects.filter(pk=value.pk, is_active=True).exists():
            raise serializers.ValidationError("Product not found or inactive.")
        return value

    def validate_course(self, value):
        if not Course.objects.filter(pk=value.pk, is_active=True).exists():
            raise serializers.ValidationError("Course not found or inactive.")
        return value

    def validate(self, data):
        instance = self.instance
        product = data.get('product', getattr(instance, 'product', None))
        course = data.get('course', getattr(instance, 'course', None))
        primary_mapping = data.get('primary_mapping', getattr(instance, 'primary_mapping', False))

        # Duplicate mapping check
        qs = ProductCourseMapping.objects.filter(product=product, course=course)
        if instance:
            qs = qs.exclude(pk=instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                "A mapping between this product and course already exists."
            )

        # Single primary mapping per product
        if primary_mapping:
            primary_qs = ProductCourseMapping.objects.filter(
                product=product, primary_mapping=True, is_active=True
            )
            if instance:
                primary_qs = primary_qs.exclude(pk=instance.pk)
            if primary_qs.exists():
                raise serializers.ValidationError(
                    "This product already has a primary course mapping. "
                    "Only one primary mapping is allowed per product."
                )

        return data
