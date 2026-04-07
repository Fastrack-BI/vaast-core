from django.conf import settings


class VaastDataRouter:
    def _is_data_app(self, app_label):
        return app_label in getattr(settings, 'VAAST_DATA_APPS', set())

    def db_for_read(self, model, **hints):
        return 'data' if self._is_data_app(model._meta.app_label) else 'default'

    def db_for_write(self, model, **hints):
        return 'data' if self._is_data_app(model._meta.app_label) else 'default'

    def allow_relation(self, obj1, obj2, **hints):
        return True

    def allow_migrate(self, db, app_label, **hints):
        if self._is_data_app(app_label):
            return db == 'data'
        return db == 'default'
