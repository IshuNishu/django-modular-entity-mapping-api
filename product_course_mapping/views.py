from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import ProductCourseMapping
from .serializers import ProductCourseMappingSerializer
from utils import get_object_or_404_custom, not_found_response


class ProductCourseMappingListCreateView(APIView):
    """
    GET  /api/product-course-mappings/   → List mappings
    POST /api/product-course-mappings/   → Create mapping
    """

    @swagger_auto_schema(
        operation_summary="List all product-course mappings",
        manual_parameters=[
            openapi.Parameter('product_id', openapi.IN_QUERY,
                              description="Filter by product ID", type=openapi.TYPE_INTEGER),
            openapi.Parameter('course_id', openapi.IN_QUERY,
                              description="Filter by course ID", type=openapi.TYPE_INTEGER),
            openapi.Parameter('is_active', openapi.IN_QUERY,
                              description="Filter by active status (true/false)",
                              type=openapi.TYPE_BOOLEAN),
            openapi.Parameter('primary_mapping', openapi.IN_QUERY,
                              description="Filter primary mappings only (true/false)",
                              type=openapi.TYPE_BOOLEAN),
        ],
        responses={200: ProductCourseMappingSerializer(many=True)},
        tags=['Product-Course Mappings'],
    )
    def get(self, request):
        queryset = ProductCourseMapping.objects.select_related('product', 'course').all()

        product_id = request.query_params.get('product_id')
        if product_id:
            queryset = queryset.filter(product_id=product_id)

        course_id = request.query_params.get('course_id')
        if course_id:
            queryset = queryset.filter(course_id=course_id)

        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')

        primary_mapping = request.query_params.get('primary_mapping')
        if primary_mapping is not None:
            queryset = queryset.filter(primary_mapping=primary_mapping.lower() == 'true')

        serializer = ProductCourseMappingSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_summary="Create a product-course mapping",
        operation_description=(
            "Creates a mapping between a product and a course.\n\n"
            "**Validation rules:**\n"
            "- Duplicate product-course pairs are rejected\n"
            "- Only one `primary_mapping=true` allowed per product\n"
            "- Both product and course must be active"
        ),
        request_body=ProductCourseMappingSerializer,
        responses={201: ProductCourseMappingSerializer, 400: openapi.Response('Validation error')},
        tags=['Product-Course Mappings'],
    )
    def post(self, request):
        serializer = ProductCourseMappingSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class ProductCourseMappingDetailView(APIView):

    def _get_mapping(self, pk):
        return get_object_or_404_custom(ProductCourseMapping, pk=pk)

    @swagger_auto_schema(
        operation_summary="Retrieve a product-course mapping",
        responses={200: ProductCourseMappingSerializer, 404: openapi.Response('Not found')},
        tags=['Product-Course Mappings'],
    )
    def get(self, request, pk):
        mapping = self._get_mapping(pk)
        if mapping is None:
            return not_found_response("ProductCourseMapping")
        return Response(ProductCourseMappingSerializer(mapping).data)

    @swagger_auto_schema(
        operation_summary="Full update a product-course mapping",
        request_body=ProductCourseMappingSerializer,
        responses={200: ProductCourseMappingSerializer, 400: openapi.Response('Validation error'), 404: openapi.Response('Not found')},
        tags=['Product-Course Mappings'],
    )
    def put(self, request, pk):
        mapping = self._get_mapping(pk)
        if mapping is None:
            return not_found_response("ProductCourseMapping")
        serializer = ProductCourseMappingSerializer(mapping, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Partial update a product-course mapping",
        request_body=ProductCourseMappingSerializer,
        responses={200: ProductCourseMappingSerializer, 400: openapi.Response('Validation error'), 404: openapi.Response('Not found')},
        tags=['Product-Course Mappings'],
    )
    def patch(self, request, pk):
        mapping = self._get_mapping(pk)
        if mapping is None:
            return not_found_response("ProductCourseMapping")
        serializer = ProductCourseMappingSerializer(mapping, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Soft delete a product-course mapping",
        responses={200: openapi.Response('Deactivated'), 404: openapi.Response('Not found')},
        tags=['Product-Course Mappings'],
    )
    def delete(self, request, pk):
        mapping = self._get_mapping(pk)
        if mapping is None:
            return not_found_response("ProductCourseMapping")
        mapping.is_active = False
        mapping.save()
        return Response({"message": "Mapping deactivated successfully."}, status=status.HTTP_200_OK)
