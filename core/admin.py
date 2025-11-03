from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Farm, WoolBatch, ProcessingStage, FabricInventory

# Register custom User model with UserAdmin
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('role', 'phone', 'address')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Additional Info', {'fields': ('role', 'phone', 'address')}),
    )
    list_filter = UserAdmin.list_filter + ('role',)

# Register Farm model
class FarmAdmin(admin.ModelAdmin):
    list_display = ('farm_name', 'farmer', 'location', 'size_acres', 'registration_date')
    list_filter = ('location',)
    search_fields = ('farm_name', 'location', 'farmer__username')

# Register WoolBatch model
class WoolBatchAdmin(admin.ModelAdmin):
    list_display = ('batch_id', 'farm', 'wool_type', 'quantity_kg', 'quality', 'production_date')
    list_filter = ('wool_type', 'quality', 'production_date')
    search_fields = ('batch_id', 'farm__farm_name', 'wool_type')

# Register ProcessingStage model
class ProcessingStageAdmin(admin.ModelAdmin):
    list_display = ('batch', 'manufacturer', 'stage_type', 'status', 'start_date', 'completion_date')
    list_filter = ('stage_type', 'status', 'start_date')
    search_fields = ('batch__batch_id', 'manufacturer__username', 'stage_type')

# Register FabricInventory model
class FabricInventoryAdmin(admin.ModelAdmin):
    list_display = ('batch', 'retailer', 'fabric_type', 'quantity_meters', 'status', 'completion_date')
    list_filter = ('fabric_type', 'status', 'completion_date')
    search_fields = ('batch__batch_id', 'retailer__username', 'fabric_type')

# Register models with admin site
admin.site.register(User, CustomUserAdmin)
admin.site.register(Farm, FarmAdmin)
admin.site.register(WoolBatch, WoolBatchAdmin)
admin.site.register(ProcessingStage, ProcessingStageAdmin)
admin.site.register(FabricInventory, FabricInventoryAdmin)
