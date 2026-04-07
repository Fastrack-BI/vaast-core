from importlib.metadata import entry_points
import importlib

for ep in entry_points(group='vaast.plugins'):
    plugin_module = ep.load()
    try:
        plugin_settings = importlib.import_module(f'{plugin_module.__name__}.settings')
    except ModuleNotFoundError:
        continue

    for app in getattr(plugin_settings, 'PLUGIN_INSTALLED_APPS', []):
        if app not in INSTALLED_APPS:
            INSTALLED_APPS.append(app)

    for url_entry in getattr(plugin_settings, 'PLUGIN_URLS', []):
        VAAST_PLUGIN_URLS.append(url_entry)

    for app_label in getattr(plugin_settings, 'PLUGIN_DATA_APPS', []):
        VAAST_DATA_APPS.add(app_label)
