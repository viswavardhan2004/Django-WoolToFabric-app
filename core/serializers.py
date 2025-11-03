from rest_framework import serializers
from .models import User, Farm, WoolBatch, ProcessingStage, FabricInventory

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'role', 'phone', 'address']
        extra_kwargs = {'password': {'write_only': True}}
    
    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user

class FarmSerializer(serializers.ModelSerializer):
    farmer_name = serializers.ReadOnlyField(source='farmer.username')
    
    class Meta:
        model = Farm
        fields = ['id', 'farmer', 'farmer_name', 'farm_name', 'location', 'size_acres', 'registration_date']

class WoolBatchSerializer(serializers.ModelSerializer):
    farm_name = serializers.ReadOnlyField(source='farm.farm_name')
    wool_type_display = serializers.ReadOnlyField(source='get_wool_type_display')
    quality_display = serializers.ReadOnlyField(source='get_quality_display')
    
    class Meta:
        model = WoolBatch
        fields = ['id', 'batch_id', 'farm', 'farm_name', 'wool_type', 'wool_type_display', 
                 'quantity_kg', 'quality', 'quality_display', 'production_date', 'notes', 'created_at']

class ProcessingStageSerializer(serializers.ModelSerializer):
    batch_id = serializers.ReadOnlyField(source='batch.batch_id')
    manufacturer_name = serializers.ReadOnlyField(source='manufacturer.username')
    stage_type_display = serializers.ReadOnlyField(source='get_stage_type_display')
    status_display = serializers.ReadOnlyField(source='get_status_display')
    
    class Meta:
        model = ProcessingStage
        fields = ['id', 'batch', 'batch_id', 'manufacturer', 'manufacturer_name', 
                 'stage_type', 'stage_type_display', 'status', 'status_display', 
                 'start_date', 'completion_date', 'notes']

class FabricInventorySerializer(serializers.ModelSerializer):
    batch_id = serializers.ReadOnlyField(source='batch.batch_id')
    retailer_name = serializers.ReadOnlyField(source='retailer.username')
    fabric_type_display = serializers.ReadOnlyField(source='get_fabric_type_display')
    status_display = serializers.ReadOnlyField(source='get_status_display')
    
    class Meta:
        model = FabricInventory
        fields = ['id', 'batch', 'batch_id', 'retailer', 'retailer_name', 
                 'fabric_type', 'fabric_type_display', 'quantity_meters', 
                 'status', 'status_display', 'completion_date', 'price_per_meter', 'notes']

class TraceabilitySerializer(serializers.Serializer):
    batch = WoolBatchSerializer()
    farm = FarmSerializer()
    processing_stages = ProcessingStageSerializer(many=True)
    fabric_inventory = FabricInventorySerializer(many=True)