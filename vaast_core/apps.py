from django.apps import AppConfig


class VaastCoreConfig(AppConfig):
    name = 'vaast_core'
    default_auto_field = 'django.db.models.BigAutoField'
    verbose_name = 'VAAST Core'

    def ready(self):
        from vaast_core.nav_registry import nav_registry
        nav_registry.register('Home', 'home', icon='house')
        nav_registry.register('Status', 'system_status', icon='activity')
