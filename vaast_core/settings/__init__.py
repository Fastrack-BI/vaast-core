from vaast_core.settings.base import *    # noqa
from vaast_core.settings.grafana import * # noqa

# Plugin discovery — runs in this module's namespace so INSTALLED_APPS etc. are in scope
from importlib.metadata import entry_points
import importlib

for _ep in entry_points(group='vaast.plugins'):
    _plugin_module = _ep.load()
    try:
        _plugin_settings = importlib.import_module(f'{_plugin_module.__name__}.settings')
    except ModuleNotFoundError:
        continue

    for _app in getattr(_plugin_settings, 'PLUGIN_INSTALLED_APPS', []):
        if _app not in INSTALLED_APPS:
            INSTALLED_APPS.append(_app)

    for _url_entry in getattr(_plugin_settings, 'PLUGIN_URLS', []):
        VAAST_PLUGIN_URLS.append(_url_entry)

    for _app_label in getattr(_plugin_settings, 'PLUGIN_DATA_APPS', []):
        VAAST_DATA_APPS.add(_app_label)
