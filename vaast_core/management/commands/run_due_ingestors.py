import logging
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = 'Run all due ingestors'

    def handle(self, *args, **options):
        from vaast_core.models import IngestorConfiguration, IngestorSyncLog
        from vaast_core.registry import ingestor_registry

        configs = IngestorConfiguration.objects.filter(enabled=True)
        now = timezone.now()

        for config in configs:
            if not self._is_due(config, now):
                continue

            ingestor_class = ingestor_registry.get(config.slug)
            if not ingestor_class:
                logger.warning('No ingestor registered for slug: %s', config.slug)
                continue

            config.is_running = True
            config.last_heartbeat = now
            config.save(update_fields=['is_running', 'last_heartbeat'])

            log = IngestorSyncLog.objects.create(
                configuration=config,
                started_at=now,
                status='running',
            )

            try:
                ingestor = ingestor_class(config.config)
                result = ingestor.run()

                completed = timezone.now()
                log.status = 'success'
                log.completed_at = completed
                log.records_processed = result.records_processed
                log.save()

                config.last_run = completed
                config.is_running = False
                config.save(update_fields=['last_run', 'is_running'])

                self.stdout.write(
                    self.style.SUCCESS(f'{config.label}: {result.records_processed} records processed')
                )

            except Exception as e:
                log.status = 'error'
                log.completed_at = timezone.now()
                log.error_message = str(e)
                log.save()

                config.is_running = False
                config.save(update_fields=['is_running'])

                logger.error('Ingestor %s failed: %s', config.slug, e)
                self.stderr.write(self.style.ERROR(f'{config.label}: {e}'))

    def _is_due(self, config, now):
        if config.last_run is None:
            return True
        if config.is_running:
            if config.last_heartbeat and config.last_heartbeat < now - timedelta(minutes=10):
                logger.warning('Resetting stale lock for ingestor: %s', config.slug)
                return True
            return False
        return now >= config.last_run + timedelta(minutes=config.frequency_minutes)
