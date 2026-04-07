import json
import logging
from importlib.metadata import entry_points
from importlib.resources import files

from django.core.management.base import BaseCommand

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Provision Grafana datasources and dashboards for installed VAAST plugins'

    def add_arguments(self, parser):
        parser.add_argument(
            '--app',
            dest='app',
            default=None,
            help='Provision a specific plugin app only (e.g. vaast_demo)',
        )

    def handle(self, *args, **options):
        from vaast_core.grafana.provisioner import GrafanaProvisioner

        provisioner = GrafanaProvisioner()
        target_app = options.get('app')

        eps = entry_points(group='vaast.plugins')
        provisioned = 0

        for ep in eps:
            app_name = ep.name
            if target_app and app_name != target_app:
                continue

            datasource, dashboards = self._load_assets(app_name)
            if not datasource and not dashboards:
                continue

            self.stdout.write(f'Provisioning {app_name}...')
            try:
                provisioner.provision_app(app_name, datasource, dashboards)
                self.stdout.write(self.style.SUCCESS(f'  {app_name} OK'))
                provisioned += 1
            except Exception as e:
                self.stderr.write(self.style.ERROR(f'  {app_name} FAILED: {e}'))

        if provisioned == 0 and target_app:
            self.stderr.write(self.style.WARNING(f'No Grafana assets found for app: {target_app}'))

    def _load_assets(self, app_name):
        try:
            package = files(app_name)
        except Exception:
            return None, []

        datasource = None
        try:
            datasource_text = (package / 'grafana' / 'datasource.json').read_text(encoding='utf-8')
            datasource = json.loads(datasource_text)
        except Exception:
            pass

        dashboards = []
        try:
            dashboards_dir = package / 'grafana' / 'dashboards'
            for f in dashboards_dir.iterdir():
                if f.name.endswith('.json'):
                    try:
                        dashboards.append(json.loads(f.read_text(encoding='utf-8')))
                    except Exception as e:
                        logger.warning('Failed to load dashboard %s: %s', f.name, e)
        except Exception:
            pass

        return datasource, dashboards
