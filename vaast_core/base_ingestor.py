from dataclasses import dataclass
from datetime import datetime


@dataclass
class IngestorStatus:
    health: str          # 'healthy' | 'warning' | 'error' | 'unconfigured'
    last_sync: datetime | None
    last_error: str | None
    records_last_sync: int | None
    message: str | None


@dataclass
class IngestorResult:
    records_processed: int
    message: str | None = None


class BaseIngestor:
    name: str = ''
    slug: str = ''
    version: str = '0.1.0'

    def __init__(self, config):
        self.config = config

    def get_status(self) -> IngestorStatus:
        raise NotImplementedError

    def run(self) -> IngestorResult:
        raise NotImplementedError

    def validate_config(self) -> list[str]:
        return []

    def initialise(self) -> None:
        pass
