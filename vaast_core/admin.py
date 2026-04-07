from django.contrib import admin
from vaast_core.models import IngestorConfiguration, IngestorSyncLog


@admin.register(IngestorConfiguration)
class IngestorConfigurationAdmin(admin.ModelAdmin):
    list_display = ['label', 'slug', 'enabled', 'frequency_minutes', 'last_run', 'is_running']
    list_filter = ['enabled', 'is_running']
    search_fields = ['label', 'slug']
    readonly_fields = ['last_run', 'is_running', 'last_heartbeat', 'created_at', 'updated_at']


@admin.register(IngestorSyncLog)
class IngestorSyncLogAdmin(admin.ModelAdmin):
    list_display = ['configuration', 'status', 'started_at', 'completed_at', 'records_processed']
    list_filter = ['status', 'configuration']
    readonly_fields = [
        'configuration', 'started_at', 'completed_at',
        'status', 'records_processed', 'error_message',
    ]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
