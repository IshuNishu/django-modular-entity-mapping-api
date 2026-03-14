from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import VendorProductMapping
from .serializers import VendorProductMappingSerializer
from utils import get_object_or_404_custom, not_found_response


class VendorProductMappingListCreateView(APIView):
    """
    GET  /api/vendor-product-mappings/   → List mappings
    POST /api/vendor-product-mappings/   → Create mapping
    """

    @swagger_auto_schema(
        operation_summary="List all vendor-product mappings",
        manual_parameters=[
            openapi.Parameter('vendor_id', openapi.IN_QUERY,
                              description="Filter by vendor ID",
                              type=openapi.TYPE_INTEGER),
            openapi.Parameter('product_id', openapi.IN_QUERY,
                              description="Filter by product ID",
                              type=openapi.TYPE_INTEGER),
            openapi.Parameter('is_active', openapi.IN_QUERY,
                              description="Filter by active status (true/false)",
                              type=openapi.TYPE_BOOLEAN),
            openapi.Parameter('primary_mapping', openapi.IN_QUERY,
                              description="Filter primary mappings only (true/false)",
                              type=openapi.TYPE_BOOLEAN),
        ],
        responses={200: VendorProductMappingSerializer(many=True)},
        tags=['Vendor-Product Mappings'],
    )
    def get(self, request):
        queryset = VendorProductMapping.objects.select_related('vendor', 'product').all()

        vendor_id = request.query_params.get('vendor_id')
        if vendor_id:
            queryset = queryset.filter(vendor_id=vendor_id)

        product_id = request.query_params.get('product_id')
        if product_id:
            queryset = queryset.filter(product_id=product_id)

        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')

        primary_mapping = request.query_params.get('primary_mapping')
        if primary_mapping is not None:
            queryset = queryset.filter(primary_mapping=primary_mapping.lower() == 'true')

        serializer = VendorProductMappingSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_summary="Create a vendor-product mapping",
        operation_description=(
            "Creates a new mapping between a vendor and a product.\n\n"
            "**Validation rules:**\n"
            "- Duplicate vendor-product pairs are rejected\n"
            "- Only one `primary_mapping=true` allowed per vendor\n"
            "- Both vendor and product must be active"
        ),
        request_body=VendorProductMappingSerializer,
        responses={
            201: VendorProductMappingSerializer,
            400: openapi.Response('Validation error'),
        },
        tags=['Vendor-Product Mappings'],
    )
    def post(self, request):
        serializer = VendorProductMappingSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class VendorProductMappingDetailView(APIView):
    """
    GET    /api/vendor-product-mappings/<id>/
    PUT    /api/vendor-product-mappings/<id>/
    PATCH  /api/vendor-product-mappings/<id>/
    DELETE /api/vendor-product-mappings/<id>/  (soft delete)
    """

    def _get_mapping(self, pk):
        return get_object_or_404_custom(VendorProductMapping, pk=pk)

    @swagger_auto_schema(
        operation_summary="Retrieve a vendor-product mapping",
        responses={200: VendorProductMappingSerializer, 404: openapi.Response('Not found')},
        tags=['Vendor-Product Mappings'],
    )
    def get(self, request, pk):
        mapping = self._get_mapping(pk)
        if mapping is None:
            return not_found_response("VendorProductMapping")
        return Response(VendorProductMappingSerializer(mapping).data)

    @swagger_auto_schema(
        operation_summary="Full update a vendor-product mapping",
        request_body=VendorProductMappingSerializer,
        responses={200: VendorProductMappingSerializer, 400: openapi.Response('Validation error'), 404: openapi.Response('Not found')},
        tags=['Vendor-Product Mappings'],
    )
    def put(self, request, pk):
        mapping = self._get_mapping(pk)
        if mapping is None:
            return not_found_response("VendorProductMapping")
        serializer = VendorProductMappingSerializer(mapping, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Partial update a vendor-product mapping",
        request_body=VendorProductMappingSerializer,
        responses={200: VendorProductMappingSerializer, 400: openapi.Response('Validation error'), 404: openapi.Response('Not found')},
        tags=['Vendor-Product Mappings'],
    )
    def patch(self, request, pk):
        mapping = self._get_mapping(pk)
        if mapping is None:
            return not_found_response("VendorProductMapping")
        serializer = VendorProductMappingSerializer(mapping, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Soft delete a vendor-product mapping",
        responses={200: openapi.Response('Deactivated'), 404: openapi.Response('Not found')},
        tags=['Vendor-Product Mappings'],
    )
    def delete(self, request, pk):
        mapping = self._get_mapping(pk)
        if mapping is None:
            return not_found_response("VendorProductMapping")
        mapping.is_active = False
        mapping.save()
        return Response({"message": "Mapping deactivated successfully."}, status=status.HTTP_200_OK)
