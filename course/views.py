from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Course
from .serializers import CourseSerializer
from utils import get_object_or_404_custom, not_found_response


class CourseListCreateView(APIView):
    """
    GET  /api/courses/   → List courses
    POST /api/courses/   → Create a course
    """

    @swagger_auto_schema(
        operation_summary="List all courses",
        manual_parameters=[
            openapi.Parameter('is_active', openapi.IN_QUERY,
                              description="Filter by active status (true/false)",
                              type=openapi.TYPE_BOOLEAN),
            openapi.Parameter('product_id', openapi.IN_QUERY,
                              description="Filter courses mapped to a specific product",
                              type=openapi.TYPE_INTEGER),
        ],
        responses={200: CourseSerializer(many=True)},
        tags=['Courses'],
    )
    def get(self, request):
        queryset = Course.objects.all()

        is_active = request.query_params.get('is_active')
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')

        product_id = request.query_params.get('product_id')
        if product_id:
            queryset = queryset.filter(
                productcoursemapping__product_id=product_id,
                productcoursemapping__is_active=True
            ).distinct()

        serializer = CourseSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_summary="Create a course",
        request_body=CourseSerializer,
        responses={201: CourseSerializer, 400: openapi.Response('Validation error')},
        tags=['Courses'],
    )
    def post(self, request):
        serializer = CourseSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)


class CourseDetailView(APIView):
    """
    GET    /api/courses/<id>/
    PUT    /api/courses/<id>/
    PATCH  /api/courses/<id>/
    DELETE /api/courses/<id>/  (soft delete)
    """

    def _get_course(self, pk):
        return get_object_or_404_custom(Course, pk=pk)

    @swagger_auto_schema(
        operation_summary="Retrieve a course",
        responses={200: CourseSerializer, 404: openapi.Response('Not found')},
        tags=['Courses'],
    )
    def get(self, request, pk):
        course = self._get_course(pk)
        if course is None:
            return not_found_response("Course")
        return Response(CourseSerializer(course).data)

    @swagger_auto_schema(
        operation_summary="Full update a course",
        request_body=CourseSerializer,
        responses={200: CourseSerializer, 400: openapi.Response('Validation error'), 404: openapi.Response('Not found')},
        tags=['Courses'],
    )
    def put(self, request, pk):
        course = self._get_course(pk)
        if course is None:
            return not_found_response("Course")
        serializer = CourseSerializer(course, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Partial update a course",
        request_body=CourseSerializer,
        responses={200: CourseSerializer, 400: openapi.Response('Validation error'), 404: openapi.Response('Not found')},
        tags=['Courses'],
    )
    def patch(self, request, pk):
        course = self._get_course(pk)
        if course is None:
            return not_found_response("Course")
        serializer = CourseSerializer(course, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response({"errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        operation_summary="Soft delete a course",
        responses={200: openapi.Response('Deleted'), 404: openapi.Response('Not found')},
        tags=['Courses'],
    )
    def delete(self, request, pk):
        course = self._get_course(pk)
        if course is None:
            return not_found_response("Course")
        course.is_active = False
        course.save()
        return Response({"message": "Course deactivated successfully."}, status=status.HTTP_200_OK)
