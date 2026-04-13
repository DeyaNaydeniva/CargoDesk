from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CustomerViewSet, VehicleViewSet, DriverViewSet, CourseViewSet

router = DefaultRouter()
router.register('customers', CustomerViewSet, basename='customers')
router.register('vehicles', VehicleViewSet, basename='vehicles')
router.register('drivers', DriverViewSet, basename='drivers')
router.register('courses', CourseViewSet, basename='courses')

urlpatterns = [
    path('', include(router.urls)),
]