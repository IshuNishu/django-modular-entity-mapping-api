from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Vendor
from .serializers import VendorSerializer
from utils import get_object_or_404_custom, not_found_response


class VendorListCreateView(APIView):
    """
    GET  /api/vendors/      → List all vendors (supports ?is_active= filter)
    POST /api/vendors/      → Create a new vendor
    """

    @swagger_auto_schema(
        operation_summary="List all vendors",
        operation_description="Returns a list of all vendors. Filter with ?is_active=true/false.",
        manual_parameters=[
            openapi.Parameter('is_active', openapi.IN_QUERY,
                              description="Filter by active status (true/false)",
                              type=openapi.TYPE_BOOLEAN),
        ],
        responses={200: VendorSerializer(many=True)},
        tags=['Vendors'],
    )
    def get(self, request):
        queryset = Vendor.objects.all()
        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        serializer = VendorSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_summary="Create a vendor",
        operation_description="Creates a new vendor. Code must be unique.",
        request_body=VendorSerializer,
        responses={
            201: VendorSerializer,
            400: openapi.Response('Validation error'),
        },
        tags=['Vendors'],
    )
    def post(self, request):
        serializer = VendorSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class VendorDetailView(APIView):
    """
    GET    /api/vendors/<id>/  → Retrieve vendor
    PUT    /api/vendors/<id>/  → Full update
    PATCH  /api/vendors/<id>/  → Partial update
    DELETE /api/vendors/<id>/  → Delete (hard delete)
    """

    def _get_vendor(self, pk):
        return get_object_or_404_custom(Vendor, pk=pk)

    @swagger_auto_schema(
        operation_summary="Retrieve a vendor",
        responses={200: VendorSerializer, 404: openapi.Response('Not found')},
        tags=['Vendors'],
    )
    def get(self, request, pk):
        vendor = self._get_vendor(pk)
        if vendor is None:
            return not_found_response("Vendor")
        serializer = VendorSerializer(vendor)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_summary="Full update a vendor",
        request_body=VendorSerializer,
        responses={200: VendorSerializer, 400: openapi.Response('Validation error'), 404: openapi.Response('Not found')},
        tags=['Vendors'],
    )
    def put(self, request, pk):
        vendor = self._get_vendor(pk)
        if vendor is None:
            return not_found_response("Vendor")
        serializer = VendorSerializer(vendor, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Partial update a vendor",
        request_body=VendorSerializer,
        responses={200: VendorSerializer, 400: openapi.Response('Validation error'), 404: openapi.Response('Not found')},
        tags=['Vendors'],
    )
    def patch(self, request, pk):
        vendor = self._get_vendor(pk)
        if vendor is None:
            return not_found_response("Vendor")
        serializer = VendorSerializer(vendor, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Delete a vendor (soft delete)",
        operation_description="Sets is_active=False instead of deleting the record.",
        responses={200: openapi.Response('Deleted'), 404: openapi.Response('Not found')},
        tags=['Vendors'],
    )
    def delete(self, request, pk):
        vendor = self._get_vendor(pk)
        if vendor is None:
            return not_found_response("Vendor")
        vendor.is_active = False
        vendor.save()
        return Response({"message": "Vendor deactivated successfully."}, status=status.HTTP_200_OK)
