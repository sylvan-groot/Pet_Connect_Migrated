# Register your models here.
from django.contrib import admin

from pets.apiModels.models import AdoptionCenter

@admin.register(AdoptionCenter)
class AdoptionCenterAdmin(admin.ModelAdmin):
    # Fields to display in the list view
    list_display = ('name', 'owner', 'email', 'status', 'created_at', 'updated_at')
    
    # Add filters for easy navigation
    list_filter = ('status', 'created_at', 'updated_at')
    
    # Search functionality for quick lookups
    search_fields = ('name', 'email', 'phone_number', 'unique_code')
    
    # Fields to display in the edit view
    fields = ('name', 'email', 'phone_number', 'address', 'description', 'website', 'profile_picture', 'status', 'owner', 'unique_code', 'created_at', 'updated_at')
    
    # Make read-only fields for data that shouldn't be edited
    readonly_fields = ('created_at', 'updated_at', 'unique_code')
    
    # Actions for approving or declining adoption centers
    actions = ['approve_centers', 'decline_centers']

    def approve_centers(self, request, queryset):
        queryset.update(status='approved')
        self.message_user(request, f"{queryset.count()} adoption center(s) approved.")
    approve_centers.short_description = "Approve selected centers"

    def decline_centers(self, request, queryset):
        queryset.update(status='declined')
        self.message_user(request, f"{queryset.count()} adoption center(s) declined.")
    decline_centers.short_description = "Decline selected centers"
