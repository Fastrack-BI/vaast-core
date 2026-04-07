import requests
from django.conf import settings


class GrafanaAPIError(Exception):
    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.status_code = status_code


class GrafanaClient:
    def __init__(self):
        self.base_url = settings.GRAFANA['url'].rstrip('/')
        self.headers = {
            'Authorization': f"Bearer {settings.GRAFANA['token']}",
            'Content-Type': 'application/json',
        }

    def _request(self, method, path, **kwargs):
        url = f'{self.base_url}{path}'
        response = requests.request(method, url, headers=self.headers, **kwargs)
        if not response.ok:
            raise GrafanaAPIError(
                f'{method} {path} → {response.status_code}: {response.text}',
                status_code=response.status_code,
            )
        return response

    def health_check(self) -> bool:
        try:
            self._request('GET', '/api/health')
            return True
        except Exception:
            return False

    def get_datasource_by_uid(self, uid: str) -> dict | None:
        try:
            response = self._request('GET', f'/api/datasources/uid/{uid}')
            return response.json()
        except GrafanaAPIError as e:
            if e.status_code == 404:
                return None
            raise

    def provision_datasource(self, definition: dict) -> dict:
        uid = definition.get('uid')
        existing = self.get_datasource_by_uid(uid) if uid else None
        if existing:
            response = self._request(
                'PUT',
                f'/api/datasources/{existing["id"]}',
                json=definition,
            )
        else:
            response = self._request('POST', '/api/datasources', json=definition)
        return response.json()

    def provision_dashboard(self, dashboard_json: dict, folder_uid: str = None) -> dict:
        payload = {
            'dashboard': dashboard_json,
            'overwrite': True,
            'folderId': 0,
        }
        if folder_uid:
            payload['folderUid'] = folder_uid
        response = self._request('POST', '/api/dashboards/db', json=payload)
        return response.json()

    def delete_datasource_by_uid(self, uid: str) -> None:
        self._request('DELETE', f'/api/datasources/uid/{uid}')
