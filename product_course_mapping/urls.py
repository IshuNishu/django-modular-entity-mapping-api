from django.urls import path
from .views import ProductCourseMappingListCreateView, ProductCourseMappingDetailView

urlpatterns = [
    path('product-course-mappings/', ProductCourseMappingListCreateView.as_view(), name='pc-mapping-list-create'),
    path('product-course-mappings/<int:pk>/', ProductCourseMappingDetailView.as_view(), name='pc-mapping-detail'),
]
