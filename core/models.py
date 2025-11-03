"""
Models for WoolTrack application.
"""
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
import uuid


class User(AbstractUser):
    """Custom User with roles."""
    ROLE_CHOICES = [
        ('farmer', 'Farmer'),
        ('manufacturer', 'Manufacturer'),
        ('retailer', 'Retailer'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class Farm(models.Model):
    """Farm registered by farmers."""
    farmer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='farms')
    farm_name = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    size_acres = models.DecimalField(max_digits=10, decimal_places=2)
    registration_date = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return f"{self.farm_name} - {self.location}"


class WoolBatch(models.Model):
    """Wool batch produced by farmers."""
    WOOL_TYPE_CHOICES = [
        ('merino', 'Merino'),
        ('cashmere', 'Cashmere'),
        ('alpaca', 'Alpaca'),
        ('sheep', 'Sheep Wool'),
        ('mohair', 'Mohair'),
    ]
    QUALITY_CHOICES = [
        ('premium', 'Premium'),
        ('standard', 'Standard'),
        ('basic', 'Basic'),
    ]
    
    batch_id = models.CharField(max_length=50, unique=True, default=uuid.uuid4)
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name='batches')
    wool_type = models.CharField(max_length=20, choices=WOOL_TYPE_CHOICES)
    quantity_kg = models.DecimalField(max_digits=10, decimal_places=2)
    quality = models.CharField(max_length=20, choices=QUALITY_CHOICES)
    production_date = models.DateField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return f"Batch {self.batch_id} - {self.wool_type}"


class ProcessingStage(models.Model):
    """Processing stages by manufacturers."""
    STAGE_CHOICES = [
        ('cleaning', 'Cleaning'),
        ('spinning', 'Spinning'),
        ('dyeing', 'Dyeing'),
        ('weaving', 'Weaving'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]
    
    batch = models.ForeignKey(WoolBatch, on_delete=models.CASCADE, related_name='processing_stages')
    manufacturer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='processed_batches')
    stage_type = models.CharField(max_length=20, choices=STAGE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    start_date = models.DateTimeField(default=timezone.now)
    completion_date = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.batch.batch_id} - {self.get_stage_type_display()}"


class FabricInventory(models.Model):
    """Fabric inventory by retailers."""
    FABRIC_TYPE_CHOICES = [
        ('plain', 'Plain Fabric'),
        ('twill', 'Twill'),
        ('satin', 'Satin'),
        ('knit', 'Knit'),
        ('blend', 'Blend'),
    ]
    STATUS_CHOICES = [
        ('in_stock', 'In Stock'),
        ('sold', 'Sold'),
        ('reserved', 'Reserved'),
    ]
    
    batch = models.ForeignKey(WoolBatch, on_delete=models.CASCADE, related_name='fabric_inventory')
    retailer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='inventory')
    fabric_type = models.CharField(max_length=20, choices=FABRIC_TYPE_CHOICES)
    quantity_meters = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_stock')
    completion_date = models.DateTimeField(default=timezone.now)
    price_per_meter = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    notes = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.fabric_type} - {self.quantity_meters}m"