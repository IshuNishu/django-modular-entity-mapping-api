from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Product
from .serializers import ProductSerializer
from utils import get_object_or_404_custom, not_found_response


class ProductListCreateView(APIView):
    """
    GET  /api/products/   → List products (supports ?is_active= filter)
    POST /api/products/   → Create a product
    """

    @swagger_auto_schema(
        operation_summary="List all products",
        manual_parameters=[
            openapi.Parameter('is_active', openapi.IN_QUERY,
                              description="Filter by active status (true/false)",
                              type=openapi.TYPE_BOOLEAN),
            openapi.Parameter('vendor_id', openapi.IN_QUERY,
                              description="Filter products mapped to a specific vendor",
                              type=openapi.TYPE_INTEGER),
        ],
        responses={200: ProductSerializer(many=True)},
        tags=['Products'],
    )
    def get(self, request):
        queryset = Product.objects.all()

        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')

        vendor_id = request.query_params.get('vendor_id')
        if vendor_id:
            queryset = queryset.filter(
                vendorproductmapping__vendor_id=vendor_id,
                vendorproductmapping__is_active=True
            ).distinct()

        serializer = ProductSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_summary="Create a product",
        request_body=ProductSerializer,
        responses={201: ProductSerializer, 400: openapi.Response('Validation error')},
        tags=['Products'],
    )
    def post(self, request):
        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class ProductDetailView(APIView):
    """
    GET    /api/products/<id>/
    PUT    /api/products/<id>/
    PATCH  /api/products/<id>/
    DELETE /api/products/<id>/  (soft delete)
    """

    def _get_product(self, pk):
        return get_object_or_404_custom(Product, pk=pk)

    @swagger_auto_schema(
        operation_summary="Retrieve a product",
        responses={200: ProductSerializer, 404: openapi.Response('Not found')},
        tags=['Products'],
    )
    def get(self, request, pk):
        product = self._get_product(pk)
        if product is None:
            return not_found_response("Product")
        return Response(ProductSerializer(product).data)

    @swagger_auto_schema(
        operation_summary="Full update a product",
        request_body=ProductSerializer,
        responses={200: ProductSerializer, 400: openapi.Response('Validation error'), 404: openapi.Response('Not found')},
        tags=['Products'],
    )
    def put(self, request, pk):
        product = self._get_product(pk)
        if product is None:
            return not_found_response("Product")
        serializer = ProductSerializer(product, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Partial update a product",
        request_body=ProductSerializer,
        responses={200: ProductSerializer, 400: openapi.Response('Validation error'), 404: openapi.Response('Not found')},
        tags=['Products'],
    )
    def patch(self, request, pk):
        product = self._get_product(pk)
        if product is None:
            return not_found_response("Product")
        serializer = ProductSerializer(product, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Soft delete a product",
        responses={200: openapi.Response('Deleted'), 404: openapi.Response('Not found')},
        tags=['Products'],
    )
    def delete(self, request, pk):
        product = self._get_product(pk)
        if product is None:
            return not_found_response("Product")
        product.is_active = False
        product.save()
        return Response({"message": "Product deactivated successfully."}, status=status.HTTP_200_OK)
