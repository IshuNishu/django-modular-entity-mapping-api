from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import CourseCertificationMapping
from .serializers import CourseCertificationMappingSerializer
from utils import get_object_or_404_custom, not_found_response


class CourseCertificationMappingListCreateView(APIView):
    """
    GET  /api/course-certification-mappings/   → List mappings
    POST /api/course-certification-mappings/   → Create mapping
    """

    @swagger_auto_schema(
        operation_summary="List all course-certification mappings",
        manual_parameters=[
            openapi.Parameter('course_id', openapi.IN_QUERY,
                              description="Filter by course ID", type=openapi.TYPE_INTEGER),
            openapi.Parameter('certification_id', openapi.IN_QUERY,
                              description="Filter by certification ID", type=openapi.TYPE_INTEGER),
            openapi.Parameter('is_active', openapi.IN_QUERY,
                              description="Filter by active status (true/false)",
                              type=openapi.TYPE_BOOLEAN),
            openapi.Parameter('primary_mapping', openapi.IN_QUERY,
                              description="Filter primary mappings only (true/false)",
                              type=openapi.TYPE_BOOLEAN),
        ],
        responses={200: CourseCertificationMappingSerializer(many=True)},
        tags=['Course-Certification Mappings'],
    )
    def get(self, request):
        queryset = CourseCertificationMapping.objects.select_related('course', 'certification').all()

        course_id = request.query_params.get('course_id')
        if course_id:
            queryset = queryset.filter(course_id=course_id)

        certification_id = request.query_params.get('certification_id')
        if certification_id:
            queryset = queryset.filter(certification_id=certification_id)

        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')

        primary_mapping = request.query_params.get('primary_mapping')
        if primary_mapping is not None:
            queryset = queryset.filter(primary_mapping=primary_mapping.lower() == 'true')

        serializer = CourseCertificationMappingSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_summary="Create a course-certification mapping",
        operation_description=(
            "Creates a mapping between a course and a certification.\n\n"
            "**Validation rules:**\n"
            "- Duplicate course-certification pairs are rejected\n"
            "- Only one `primary_mapping=true` allowed per course\n"
            "- Both course and certification must be active"
        ),
        request_body=CourseCertificationMappingSerializer,
        responses={201: CourseCertificationMappingSerializer, 400: openapi.Response('Validation error')},
        tags=['Course-Certification Mappings'],
    )
    def post(self, request):
        serializer = CourseCertificationMappingSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class CourseCertificationMappingDetailView(APIView):
    """
    GET    /api/course-certification-mappings/<id>/
    PUT    /api/course-certification-mappings/<id>/
    PATCH  /api/course-certification-mappings/<id>/
    DELETE /api/course-certification-mappings/<id>/  (soft delete)
    """

    def _get_mapping(self, pk):
        return get_object_or_404_custom(CourseCertificationMapping, pk=pk)

    @swagger_auto_schema(
        operation_summary="Retrieve a course-certification mapping",
        responses={200: CourseCertificationMappingSerializer, 404: openapi.Response('Not found')},
        tags=['Course-Certification Mappings'],
    )
    def get(self, request, pk):
        mapping = self._get_mapping(pk)
        if mapping is None:
            return not_found_response("CourseCertificationMapping")
        return Response(CourseCertificationMappingSerializer(mapping).data)

    @swagger_auto_schema(
        operation_summary="Full update a course-certification mapping",
        request_body=CourseCertificationMappingSerializer,
        responses={200: CourseCertificationMappingSerializer, 400: openapi.Response('Validation error'), 404: openapi.Response('Not found')},
        tags=['Course-Certification Mappings'],
    )
    def put(self, request, pk):
        mapping = self._get_mapping(pk)
        if mapping is None:
            return not_found_response("CourseCertificationMapping")
        serializer = CourseCertificationMappingSerializer(mapping, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Partial update a course-certification mapping",
        request_body=CourseCertificationMappingSerializer,
        responses={200: CourseCertificationMappingSerializer, 400: openapi.Response('Validation error'), 404: openapi.Response('Not found')},
        tags=['Course-Certification Mappings'],
    )
    def patch(self, request, pk):
        mapping = self._get_mapping(pk)
        if mapping is None:
            return not_found_response("CourseCertificationMapping")
        serializer = CourseCertificationMappingSerializer(mapping, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Soft delete a course-certification mapping",
        responses={200: openapi.Response('Deactivated'), 404: openapi.Response('Not found')},
        tags=['Course-Certification Mappings'],
    )
    def delete(self, request, pk):
        mapping = self._get_mapping(pk)
        if mapping is None:
            return not_found_response("CourseCertificationMapping")
        mapping.is_active = False
        mapping.save()
        return Response({"message": "Mapping deactivated successfully."}, status=status.HTTP_200_OK)
