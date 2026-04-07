from vaast_core.nav_registry import nav_registry


def nav_items(request):
    return {'nav_items': nav_registry.all()}
