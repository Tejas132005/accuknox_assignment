import threading
import time

from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import ProbeRecord, SignalAudit


@receiver(post_save, sender=ProbeRecord, dispatch_uid="signals_demo.probe_record_post_save")
def create_signal_audit(sender, instance, created, raw, using, **kwargs):
    
    """
    A normal synchronous receiver.

    The receiver intentionally performs a database write. It also captures
    its thread identity so the caller can compare it with the receiver.
    """
    
    if raw or not created:
        return

    if instance.delay_seconds > 0:
        time.sleep(instance.delay_seconds)

    current_thread = threading.current_thread()

    SignalAudit.objects.using(using).create(
        probe_id=instance.pk,
        receiver_thread_id=current_thread.ident or 0,
        receiver_thread_name=current_thread.name,
    )
