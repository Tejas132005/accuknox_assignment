from django.db import models


class ProbeRecord(models.Model):
    """
    Saving this model fires post_save. delay_seconds is used only to make
    synchronous execution visible in the timing demonstration.
    """
    name = models.CharField(max_length=100)
    delay_seconds = models.FloatField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.pk}: {self.name}"


class SignalAudit(models.Model):
    """A database side-effect created by the post_save receiver."""
    probe = models.ForeignKey(
        ProbeRecord,
        on_delete=models.CASCADE,
        related_name="signal_audits",
    )
    receiver_thread_id = models.PositiveBigIntegerField()
    receiver_thread_name = models.CharField(max_length=100)
    received_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Audit for ProbeRecord #{self.probe_id}"
