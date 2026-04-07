import os

GRAFANA = {
    'url': os.environ.get('GRAFANA_URL', 'http://127.0.0.1:3000'),
    'token': os.environ.get('GRAFANA_SERVICE_ACCOUNT_TOKEN', ''),
    'datasource_uid': os.environ.get('GRAFANA_DATASOURCE_UID', 'vaast-data'),
}
