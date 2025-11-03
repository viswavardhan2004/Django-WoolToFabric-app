from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count
from django.http import JsonResponse
from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from decimal import Decimal, InvalidOperation
from django.db import IntegrityError

from .models import User, Farm, WoolBatch, ProcessingStage, FabricInventory
from .serializers import (
    UserSerializer, FarmSerializer, WoolBatchSerializer,
    ProcessingStageSerializer, FabricInventorySerializer, TraceabilitySerializer
)

# Custom permission classes
class IsFarmer(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'farmer'

class IsManufacturer(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'manufacturer'

class IsRetailer(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'retailer'

# Frontend Views
def index(request):
    """Home page view"""
    return render(request, 'core/index.html')

def login_view(request):
    """Login view"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('core:dashboard')
        else:
            messages.error(request, 'Invalid username or password')
    return render(request, 'core/login.html')

def logout_view(request):
    """Logout view"""
    logout(request)
    return redirect('core:index')

def register(request):
    """User registration view"""
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        role = request.POST.get('role')
        
        if password != confirm_password:
            messages.error(request, 'Passwords do not match')
            return render(request, 'core/register.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return render(request, 'core/register.html')
        
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            role=role
        )
        login(request, user)
        return redirect('core:dashboard')
    
    return render(request, 'core/register.html')

@login_required
def dashboard(request):
    """Dashboard view based on user role"""
    user = request.user
    context = {}
    
    # Common statistics
    total_wool = WoolBatch.objects.aggregate(total=Sum('quantity_kg'))['total'] or 0
    processing_batches = ProcessingStage.objects.filter(status='in_progress').count()
    completed_fabrics = FabricInventory.objects.filter(status='in_stock').count()
    
    context.update({
        'total_wool': total_wool,
        'processing_batches': processing_batches,  # Match the template variable name
        'completed_fabrics': completed_fabrics
    })
    
    if user.role == 'farmer':
        # Farmer-specific data
        farms = Farm.objects.filter(farmer=user)
        batches = WoolBatch.objects.filter(farm__farmer=user)
        
        context.update({
            'farms': farms,
            'wool_batches': batches,  # Match the template variable name
            'farm_count': farms.count(),
            'batch_count': batches.count(),
            'total_batches': batches.count(),  # Match the template variable name
        })
    
    elif user.role == 'manufacturer':
        # Manufacturer-specific data
        processing_stages = ProcessingStage.objects.filter(manufacturer=user)
        
        context.update({
            'processing_stages': processing_stages,
            'pending_count': processing_stages.filter(status='pending').count(),
            'in_progress_count': processing_stages.filter(status='in_progress').count(),
            'completed_count': processing_stages.filter(status='completed').count(),
        })
    
    elif user.role == 'retailer':
        # Retailer-specific data
        inventory = FabricInventory.objects.filter(retailer=user)
        
        context.update({
            'inventory': inventory,
            'fabrics': inventory,  # Add this line for template compatibility
            'in_stock_count': inventory.filter(status='in_stock').count(),
            'sold_count': inventory.filter(status='sold').count(),
            'reserved_count': inventory.filter(status='reserved').count(),
        })
    
    # Use the common dashboard template for all roles
    return render(request, 'core/dashboard.html', context)

# Farm views
@login_required
def farm_list(request):
    """List all farms for the current farmer"""
    if request.user.role != 'farmer':
        messages.error(request, 'Only farmers can access this page')
        return redirect('core:dashboard')
    
    farms = Farm.objects.filter(farmer=request.user)
    return render(request, 'core/farm_list.html', {'farms': farms})

@login_required
def farm_create(request):
    """Create a new farm"""
    if request.user.role != 'farmer':
        messages.error(request, 'Only farmers can access this page')
        return redirect('core:dashboard')
    
    if request.method == 'POST':
        farm_name = (request.POST.get('farm_name') or '').strip()
        location = (request.POST.get('location') or '').strip()
        size_acres = (request.POST.get('size_acres') or '').strip()

        # Basic validation
        if not farm_name or not location or not size_acres:
            messages.error(request, 'Please fill in all required fields.')
            return render(request, 'core/farm_form.html', {
                'farm': {
                    'farm_name': farm_name,
                    'location': location,
                    'size_acres': size_acres,
                }
            })
        
        # Validate size_acres numeric
        try:
            size_acres_val = Decimal(size_acres)
        except InvalidOperation:
            messages.error(request, 'Size (acres) must be a valid number.')
            return render(request, 'core/farm_form.html', {
                'farm': {
                    'farm_name': farm_name,
                    'location': location,
                    'size_acres': size_acres,
                }
            })
        
        try:
            farm = Farm.objects.create(
                farmer=request.user,
                farm_name=farm_name,
                location=location,
                size_acres=size_acres_val
            )
            messages.success(request, 'Farm created successfully')
            return redirect('core:farm_detail', pk=farm.pk)
        except IntegrityError:
            messages.error(request, 'Failed to create farm due to invalid data.')
            return render(request, 'core/farm_form.html', {
                'farm': {
                    'farm_name': farm_name,
                    'location': location,
                    'size_acres': size_acres,
                }
            })
        
    return render(request, 'core/farm_form.html', {'farm': {}})

@login_required
def farm_detail(request, pk):
    """View farm details"""
    farm = get_object_or_404(Farm, pk=pk)
    if request.user.role != 'farmer' or farm.farmer != request.user:
        messages.error(request, 'You do not have permission to view this farm')
        return redirect('core:dashboard')
    
    batches = WoolBatch.objects.filter(farm=farm)
    return render(request, 'core/farm_detail.html', {'farm': farm, 'batches': batches})

@login_required
def farm_update(request, pk):
    """Update farm details"""
    farm = get_object_or_404(Farm, pk=pk)
    if request.user.role != 'farmer' or farm.farmer != request.user:
        messages.error(request, 'You do not have permission to edit this farm')
        return redirect('core:dashboard')
    
    if request.method == 'POST':
        farm.farm_name = request.POST.get('farm_name')
        farm.location = request.POST.get('location')
        farm.size_acres = request.POST.get('size_acres')
        farm.save()
        messages.success(request, 'Farm updated successfully')
        return redirect('core:farm_detail', pk=farm.pk)
    
    return render(request, 'core/farm_form.html', {'farm': farm})

@login_required
def farm_delete(request, pk):
    """Delete a farm"""
    farm = get_object_or_404(Farm, pk=pk)
    if request.user.role != 'farmer' or farm.farmer != request.user:
        messages.error(request, 'You do not have permission to delete this farm')
        return redirect('core:dashboard')
    
    if request.method == 'POST':
        farm.delete()
        messages.success(request, 'Farm deleted successfully')
        return redirect('core:farm_list')
    
    return render(request, 'core/farm_confirm_delete.html', {'farm': farm})

# Wool Batch views
@login_required
def batch_list(request):
    """List all wool batches"""
    if request.user.role == 'farmer':
        batches = WoolBatch.objects.filter(farm__farmer=request.user)
    else:
        batches = WoolBatch.objects.all()
    
    return render(request, 'core/batch_list.html', {'batches': batches})

@login_required
def batch_create(request):
    """Create a new wool batch"""
    if request.user.role != 'farmer':
        messages.error(request, 'Only farmers can create wool batches')
        return redirect('core:dashboard')
    
    farms = Farm.objects.filter(farmer=request.user)
    
    if request.method == 'POST':
        farm_id = request.POST.get('farm')
        wool_type = request.POST.get('wool_type')
        quantity_kg = request.POST.get('quantity_kg')
        quality = request.POST.get('quality')
        production_date = request.POST.get('production_date')
        notes = request.POST.get('notes', '')
        
        farm = get_object_or_404(Farm, pk=farm_id, farmer=request.user)
        
        batch = WoolBatch.objects.create(
            farm=farm,
            wool_type=wool_type,
            quantity_kg=quantity_kg,
            quality=quality,
            production_date=production_date,
            notes=notes
        )
        messages.success(request, 'Wool batch created successfully')
        return redirect('core:batch_detail', batch_id=batch.batch_id)
    
    return render(request, 'core/woolbatch_form.html', {'farms': farms})

@login_required
def batch_detail(request, batch_id):
    """View wool batch details"""
    batch = get_object_or_404(WoolBatch, batch_id=batch_id)
    
    # Check permissions based on role
    if request.user.role == 'farmer' and batch.farm.farmer != request.user:
        messages.error(request, 'You do not have permission to view this batch')
        return redirect('core:dashboard')
    
    processing_stages = ProcessingStage.objects.filter(batch=batch)
    fabric_inventory = FabricInventory.objects.filter(batch=batch)
    
    context = {
        'batch': batch,
        'processing_stages': processing_stages,
        'fabric_inventory': fabric_inventory
    }
    
    return render(request, 'core/woolbatch_detail.html', context)

@login_required
def batch_update(request, batch_id):
    """Update wool batch details"""
    batch = get_object_or_404(WoolBatch, batch_id=batch_id)
    
    if request.user.role != 'farmer' or batch.farm.farmer != request.user:
        messages.error(request, 'You do not have permission to edit this batch')
        return redirect('core:dashboard')
    
    farms = Farm.objects.filter(farmer=request.user)
    
    if request.method == 'POST':
        farm_id = request.POST.get('farm')
        batch.farm = get_object_or_404(Farm, pk=farm_id, farmer=request.user)
        batch.wool_type = request.POST.get('wool_type')
        batch.quantity_kg = request.POST.get('quantity_kg')
        batch.quality = request.POST.get('quality')
        batch.production_date = request.POST.get('production_date')
        batch.notes = request.POST.get('notes', '')
        batch.save()
        
        messages.success(request, 'Wool batch updated successfully')
        return redirect('core:batch_detail', batch_id=batch.batch_id)
    
    return render(request, 'core/woolbatch_form.html', {'batch': batch, 'farms': farms})

@login_required
def batch_delete(request, batch_id):
    """Delete a wool batch"""
    batch = get_object_or_404(WoolBatch, batch_id=batch_id)
    
    if request.user.role != 'farmer' or batch.farm.farmer != request.user:
        messages.error(request, 'You do not have permission to delete this batch')
        return redirect('core:dashboard')
    
    if request.method == 'POST':
        batch.delete()
        messages.success(request, 'Wool batch deleted successfully')
        return redirect('core:batch_list')
    
    return render(request, 'core/woolbatch_confirm_delete.html', {'batch': batch})

# Processing Stage views
@login_required
def processing_list(request):
    """List all processing stages"""
    if request.user.role == 'manufacturer':
        processing_stages = ProcessingStage.objects.filter(manufacturer=request.user)
    elif request.user.role == 'farmer':
        processing_stages = ProcessingStage.objects.filter(batch__farm__farmer=request.user)
    else:
        processing_stages = ProcessingStage.objects.all()
    
    return render(request, 'core/processing_list.html', {'processing_stages': processing_stages})

@login_required
def processing_create(request):
    """Create a new processing stage"""
    if request.user.role != 'manufacturer':
        messages.error(request, 'Only manufacturers can create processing stages')
        return redirect('core:dashboard')
    batches = WoolBatch.objects.all()
    if request.method == 'POST':
        batch_id = request.POST.get('batch')
        stage_type = request.POST.get('stage_type')
        status = request.POST.get('status')
        notes = request.POST.get('notes', '')
        
        batch = get_object_or_404(WoolBatch, pk=batch_id)
        
        processing_stage = ProcessingStage.objects.create(
            batch=batch,
            manufacturer=request.user,
            stage_type=stage_type,
            status=status,
            notes=notes
        )
        messages.success(request, 'Processing stage created successfully')
        return redirect('core:processing_detail', pk=processing_stage.pk)
    return render(request, 'core/processingstage_form.html', {'batches': batches})

@login_required
def processing_detail(request, pk):
    """View processing stage details"""
    processing_stage = get_object_or_404(ProcessingStage, pk=pk)
    
    # Check permissions based on role
    if request.user.role == 'manufacturer' and processing_stage.manufacturer != request.user:
        messages.error(request, 'You do not have permission to view this processing stage')
        return redirect('core:dashboard')
    elif request.user.role == 'farmer' and processing_stage.batch.farm.farmer != request.user:
        messages.error(request, 'You do not have permission to view this processing stage')
        return redirect('core:dashboard')
    
    return render(request, 'core/processing_detail.html', {'processing_stage': processing_stage})

@login_required
def processing_update(request, pk):
    """Update processing stage details"""
    processing_stage = get_object_or_404(ProcessingStage, pk=pk)
    
    if request.user.role != 'manufacturer' or processing_stage.manufacturer != request.user:
        messages.error(request, 'You do not have permission to edit this processing stage')
        return redirect('core:dashboard')
    
    if request.method == 'POST':
        processing_stage.stage_type = request.POST.get('stage_type')
        processing_stage.status = request.POST.get('status')
        processing_stage.notes = request.POST.get('notes', '')
        
        if processing_stage.status == 'completed' and not processing_stage.completion_date:
            processing_stage.completion_date = timezone.now()
        
        processing_stage.save()
        messages.success(request, 'Processing stage updated successfully')
        return redirect('core:processing_detail', pk=processing_stage.pk)
    
    return render(request, 'core/processing_form.html', {'processing_stage': processing_stage})

@login_required
def processing_delete(request, pk):
    """Delete a processing stage"""
    processing_stage = get_object_or_404(ProcessingStage, pk=pk)
    
    if request.user.role != 'manufacturer' or processing_stage.manufacturer != request.user:
        messages.error(request, 'You do not have permission to delete this processing stage')
        return redirect('core:dashboard')
    
    if request.method == 'POST':
        processing_stage.delete()
        messages.success(request, 'Processing stage deleted successfully')
        return redirect('core:processing_list')
    
    return render(request, 'core/processing_confirm_delete.html', {'processing_stage': processing_stage})

# Fabric Inventory views
@login_required
def inventory_list(request):
    """List all fabric inventory"""
    if request.user.role == 'retailer':
        inventory = FabricInventory.objects.filter(retailer=request.user)
    elif request.user.role == 'manufacturer':
        inventory = FabricInventory.objects.filter(batch__processing_stages__manufacturer=request.user).distinct()
    elif request.user.role == 'farmer':
        inventory = FabricInventory.objects.filter(batch__farm__farmer=request.user)
    else:
        inventory = FabricInventory.objects.all()
    
    return render(request, 'core/inventory_list.html', {'inventory_list': inventory})

@login_required
def inventory_create(request):
    """Create a new fabric inventory item"""
    if request.user.role != 'retailer':
        messages.error(request, 'Only retailers can create fabric inventory')
        return redirect('core:dashboard')
    
    # Get all wool batches for dropdown (temporarily showing all batches for testing)
    completed_batches = WoolBatch.objects.all()
    
    if request.method == 'POST':
        batch_id = request.POST.get('batch')
        fabric_type = request.POST.get('fabric_type')
        quantity_meters = request.POST.get('quantity_meters')
        status = request.POST.get('status')
        completion_date = request.POST.get('completion_date')
        price_per_meter = request.POST.get('price_per_meter')
        notes = request.POST.get('notes', '')
        
        batch = get_object_or_404(WoolBatch, pk=batch_id)
        
        inventory = FabricInventory.objects.create(
            batch=batch,
            retailer=request.user,
            fabric_type=fabric_type,
            quantity_meters=quantity_meters,
            status=status,
            completion_date=completion_date,
            price_per_meter=price_per_meter,
            notes=notes
        )
        messages.success(request, 'Fabric inventory created successfully')
        return redirect('core:inventory_detail', pk=inventory.pk)
    
    return render(request, 'core/inventory_form.html', {'batches': completed_batches})

@login_required
def inventory_detail(request, pk):
    """View fabric inventory details"""
    inventory = get_object_or_404(FabricInventory, pk=pk)
    
    # Check permissions based on role
    if request.user.role == 'retailer' and inventory.retailer != request.user:
        messages.error(request, 'You do not have permission to view this inventory')
        return redirect('core:dashboard')
    elif request.user.role == 'farmer' and inventory.batch.farm.farmer != request.user:
        messages.error(request, 'You do not have permission to view this inventory')
        return redirect('core:dashboard')
    
    # Calculate total value
    total_value = inventory.quantity_meters * (inventory.price_per_meter or 0)
    
    return render(request, 'core/inventory_detail.html', {
        'inventory': inventory,
        'total_value': total_value
    })

@login_required
def inventory_update(request, pk):
    """Update fabric inventory details"""
    inventory = get_object_or_404(FabricInventory, pk=pk)
    
    if request.user.role != 'retailer' or inventory.retailer != request.user:
        messages.error(request, 'You do not have permission to edit this inventory')
        return redirect('core:dashboard')
    
    if request.method == 'POST':
        inventory.fabric_type = request.POST.get('fabric_type')
        inventory.quantity_meters = request.POST.get('quantity_meters')
        inventory.status = request.POST.get('status')
        inventory.price_per_meter = request.POST.get('price_per_meter')
        inventory.notes = request.POST.get('notes', '')
        inventory.save()
        
        messages.success(request, 'Fabric inventory updated successfully')
        return redirect('core:inventory_detail', pk=inventory.pk)
    
    return render(request, 'core/inventory_form.html', {'inventory': inventory})

@login_required
def inventory_delete(request, pk):
    """Delete a fabric inventory item"""
    inventory = get_object_or_404(FabricInventory, pk=pk)
    
    if request.user.role != 'retailer' or inventory.retailer != request.user:
        messages.error(request, 'You do not have permission to delete this inventory')
        return redirect('core:dashboard')
    
    if request.method == 'POST':
        inventory.delete()
        messages.success(request, 'Fabric inventory deleted successfully')
        return redirect('core:inventory_list')
    
    return render(request, 'core/inventory_confirm_delete.html', {'inventory': inventory})

# Traceability view
def trace_batch(request, batch_id):
    """Trace a wool batch from farm to fabric"""
    batch = get_object_or_404(WoolBatch, batch_id=batch_id)
    farm = batch.farm
    processing_stages = ProcessingStage.objects.filter(batch=batch).order_by('stage_type')
    fabric_inventory = FabricInventory.objects.filter(batch=batch)
    all_stages_completed = processing_stages.exists() and all(s.status == 'completed' for s in processing_stages)
    context = {
        'batch': batch,
        'farm': farm,
        'processing_stages': processing_stages,
        'fabric_inventory': fabric_inventory,
        'fabrics': fabric_inventory,
        'all_stages_completed': all_stages_completed,
    }
    return render(request, 'core/trace_batch.html', context)

# API ViewSets
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    
    def get_permissions(self):
        if self.action == 'create':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

class FarmViewSet(viewsets.ModelViewSet):
    serializer_class = FarmSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'farmer':
            return Farm.objects.filter(farmer=user)
        return Farm.objects.all()
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated(), IsFarmer()]
        return [permissions.IsAuthenticated()]
    
    def perform_create(self, serializer):
        serializer.save(farmer=self.request.user)

class WoolBatchViewSet(viewsets.ModelViewSet):
    serializer_class = WoolBatchSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'farmer':
            return WoolBatch.objects.filter(farm__farmer=user)
        return WoolBatch.objects.all()
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated(), IsFarmer()]
        return [permissions.IsAuthenticated()]

class ProcessingStageViewSet(viewsets.ModelViewSet):
    serializer_class = ProcessingStageSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'manufacturer':
            return ProcessingStage.objects.filter(manufacturer=user)
        elif user.role == 'farmer':
            return ProcessingStage.objects.filter(batch__farm__farmer=user)
        return ProcessingStage.objects.all()
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated(), IsManufacturer()]
        return [permissions.IsAuthenticated()]
    
    def perform_create(self, serializer):
        serializer.save(manufacturer=self.request.user)

class FabricInventoryViewSet(viewsets.ModelViewSet):
    serializer_class = FabricInventorySerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'retailer':
            return FabricInventory.objects.filter(retailer=user)
        elif user.role == 'manufacturer':
            return FabricInventory.objects.filter(batch__processing_stages__manufacturer=user).distinct()
        elif user.role == 'farmer':
            return FabricInventory.objects.filter(batch__farm__farmer=user)
        return FabricInventory.objects.all()
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated(), IsRetailer()]
        return [permissions.IsAuthenticated()]
    
    def perform_create(self, serializer):
        serializer.save(retailer=self.request.user)
    
    @action(detail=True, methods=['get'])
    def trace(self, request, pk=None):
        """Get full traceability information for a fabric inventory item"""
        inventory = self.get_object()
        batch = inventory.batch
        farm = batch.farm
        processing_stages = ProcessingStage.objects.filter(batch=batch)
        
        data = {
            'batch': batch,
            'farm': farm,
            'processing_stages': processing_stages,
            'fabric_inventory': [inventory]
        }
        
        serializer = TraceabilitySerializer(data)
        return Response(serializer.data)
