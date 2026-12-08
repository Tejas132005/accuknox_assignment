import threading

from django.db import transaction
from django.test import TestCase

from .models import ProbeRecord, SignalAudit


class SignalBehaviorTests(TestCase):
    def test_receiver_runs_before_save_returns(self):
        record = ProbeRecord.objects.create(name="sync-test")
        self.assertTrue(SignalAudit.objects.filter(probe=record).exists())

    def test_receiver_runs_in_calling_thread(self):
        caller_thread_id = threading.current_thread().ident
        record = ProbeRecord.objects.create(name="thread-test")
        audit = SignalAudit.objects.get(probe=record)
        self.assertEqual(audit.receiver_thread_id, caller_thread_id)

    def test_receiver_database_write_rolls_back_with_atomic_block(self):
        record_id = None
        with self.assertRaises(RuntimeError):
            with transaction.atomic():
                record = ProbeRecord.objects.create(name="rollback-test")
                record_id = record.pk
                self.assertTrue(
                    SignalAudit.objects.filter(probe_id=record_id).exists()
                )
                raise RuntimeError("force rollback")

        self.assertFalse(ProbeRecord.objects.filter(pk=record_id).exists())
        self.assertFalse(SignalAudit.objects.filter(probe_id=record_id).exists())
