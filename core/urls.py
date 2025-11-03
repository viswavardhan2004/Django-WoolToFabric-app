from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Create a router for our API views
router = DefaultRouter()
router.register(r'users', views.UserViewSet)
router.register(r'farms', views.FarmViewSet, basename='farm')
router.register(r'wool-batches', views.WoolBatchViewSet, basename='woolbatch')
router.register(r'processing-stages', views.ProcessingStageViewSet, basename='processingstage')
router.register(r'fabric-inventory', views.FabricInventoryViewSet, basename='fabricinventory')

app_name = 'core'

urlpatterns = [
    # Frontend routes
    path('', views.index, name='index'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register, name='register'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Farmer routes
    path('farms/', views.farm_list, name='farm_list'),
    path('farms/add/', views.farm_create, name='farm_create'),
    path('farms/<int:pk>/', views.farm_detail, name='farm_detail'),
    path('farms/<int:pk>/edit/', views.farm_update, name='farm_update'),
    path('farms/<int:pk>/delete/', views.farm_delete, name='farm_delete'),
    
    # Wool batch routes
    path('batches/', views.batch_list, name='batch_list'),
    path('batches/add/', views.batch_create, name='batch_create'),
    path('batches/<str:batch_id>/', views.batch_detail, name='batch_detail'),
    path('batches/<str:batch_id>/edit/', views.batch_update, name='batch_update'),
    path('batches/<str:batch_id>/delete/', views.batch_delete, name='batch_delete'),
    
    # Processing stage routes
    path('processing/', views.processing_list, name='processing_list'),
    path('processing/add/', views.processing_create, name='processing_create'),
    path('processing/<int:pk>/', views.processing_detail, name='processing_detail'),
    path('processing/<int:pk>/edit/', views.processing_update, name='processing_update'),
    path('processing/<int:pk>/delete/', views.processing_delete, name='processing_delete'),
    
    # Fabric inventory routes
    path('inventory/', views.inventory_list, name='inventory_list'),
    path('inventory/add/', views.inventory_create, name='inventory_create'),
    path('inventory/<int:pk>/', views.inventory_detail, name='inventory_detail'),
    path('inventory/<int:pk>/edit/', views.inventory_update, name='inventory_update'),
    path('inventory/<int:pk>/delete/', views.inventory_delete, name='inventory_delete'),
    
    # Traceability
    path('trace/<str:batch_id>/', views.trace_batch, name='trace_batch'),
    
    # API routes
    path('api/', include(router.urls)),
    path('api-auth/', include('rest_framework.urls')),
]