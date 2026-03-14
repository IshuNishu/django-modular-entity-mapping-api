from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Certification
from .serializers import CertificationSerializer
from utils import get_object_or_404_custom, not_found_response


class CertificationListCreateView(APIView):
    """
    GET  /api/certifications/   → List certifications
    POST /api/certifications/   → Create a certification
    """

    @swagger_auto_schema(
        operation_summary="List all certifications",
        manual_parameters=[
            openapi.Parameter('is_active', openapi.IN_QUERY,
                              description="Filter by active status (true/false)",
                              type=openapi.TYPE_BOOLEAN),
            openapi.Parameter('course_id', openapi.IN_QUERY,
                              description="Filter certifications mapped to a specific course",
                              type=openapi.TYPE_INTEGER),
        ],
        responses={200: CertificationSerializer(many=True)},
        tags=['Certifications'],
    )
    def get(self, request):
        queryset = Certification.objects.all()

        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')

        course_id = request.query_params.get('course_id')
        if course_id:
            queryset = queryset.filter(
                coursecertificationmapping__course_id=course_id,
                coursecertificationmapping__is_active=True
            ).distinct()

        serializer = CertificationSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_summary="Create a certification",
        request_body=CertificationSerializer,
        responses={201: CertificationSerializer, 400: openapi.Response('Validation error')},
        tags=['Certifications'],
    )
    def post(self, request):
        serializer = CertificationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class CertificationDetailView(APIView):
    """
    GET    /api/certifications/<id>/
    PUT    /api/certifications/<id>/
    PATCH  /api/certifications/<id>/
    DELETE /api/certifications/<id>/  (soft delete)
    """

    def _get_cert(self, pk):
        return get_object_or_404_custom(Certification, pk=pk)

    @swagger_auto_schema(
        operation_summary="Retrieve a certification",
        responses={200: CertificationSerializer, 404: openapi.Response('Not found')},
        tags=['Certifications'],
    )
    def get(self, request, pk):
        cert = self._get_cert(pk)
        if cert is None:
            return not_found_response("Certification")
        return Response(CertificationSerializer(cert).data)

    @swagger_auto_schema(
        operation_summary="Full update a certification",
        request_body=CertificationSerializer,
        responses={200: CertificationSerializer, 400: openapi.Response('Validation error'), 404: openapi.Response('Not found')},
        tags=['Certifications'],
    )
    def put(self, request, pk):
        cert = self._get_cert(pk)
        if cert is None:
            return not_found_response("Certification")
        serializer = CertificationSerializer(cert, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Partial update a certification",
        request_body=CertificationSerializer,
        responses={200: CertificationSerializer, 400: openapi.Response('Validation error'), 404: openapi.Response('Not found')},
        tags=['Certifications'],
    )
    def patch(self, request, pk):
        cert = self._get_cert(pk)
        if cert is None:
            return not_found_response("Certification")
        serializer = CertificationSerializer(cert, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Soft delete a certification",
        responses={200: openapi.Response('Deleted'), 404: openapi.Response('Not found')},
        tags=['Certifications'],
    )
    def delete(self, request, pk):
        cert = self._get_cert(pk)
        if cert is None:
            return not_found_response("Certification")
        cert.is_active = False
        cert.save()
        return Response({"message": "Certification deactivated successfully."}, status=status.HTTP_200_OK)
