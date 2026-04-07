import os
import re


def _substitute_env_tokens(obj):
    """Recursively replace ${ENV_VAR} tokens with os.environ values."""
    if isinstance(obj, str):
        return re.sub(
            r'\$\{([^}]+)\}',
            lambda m: os.environ.get(m.group(1), m.group(0)),
            obj,
        )
    if isinstance(obj, dict):
        return {k: _substitute_env_tokens(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_substitute_env_tokens(item) for item in obj]
    return obj


class GrafanaProvisioner:
    def __init__(self):
        from vaast_core.grafana.client import GrafanaClient
        self.client = GrafanaClient()

    def provision_app(self, app_name: str, datasource: dict | None, dashboards: list[dict]) -> None:
        """
        Idempotent — safe to call repeatedly.
        Upserts datasource if provided, then upserts each dashboard.
        Substitutes ${ENV_VAR} tokens in JSON before provisioning.
        """
        if datasource:
            substituted = _substitute_env_tokens(datasource)
            self.client.provision_datasource(substituted)

        for dashboard in dashboards:
            substituted = _substitute_env_tokens(dashboard)
            self.client.provision_dashboard(substituted)
