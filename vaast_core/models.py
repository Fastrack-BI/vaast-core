from django.db import models


class IngestorConfiguration(models.Model):
    slug = models.CharField(max_length=64, unique=True)
    label = models.CharField(max_length=128)
    enabled = models.BooleanField(default=True)
    frequency_minutes = models.PositiveIntegerField(default=60)
    config = models.JSONField(default=dict)
    last_run = models.DateTimeField(null=True, blank=True)
    is_running = models.BooleanField(default=False)
    last_heartbeat = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['label']

    def __str__(self):
        return self.label


class IngestorSyncLog(models.Model):
    STATUS_CHOICES = [
        ('running', 'Running'),
        ('success', 'Success'),
        ('error', 'Error'),
        ('partial', 'Partial'),
    ]

    configuration = models.ForeignKey(
        IngestorConfiguration,
        on_delete=models.CASCADE,
        related_name='sync_logs',
    )
    started_at = models.DateTimeField()
    completed_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES)
    records_processed = models.IntegerField(default=0)
    error_message = models.TextField(null=True, blank=True)

    class Meta:
        ordering = ['-started_at']

    def __str__(self):
        return f'{self.configuration.label} — {self.status} @ {self.started_at}'
