import threading
import time

from django.core.management.base import BaseCommand
from django.db import transaction

from signals_demo.models import ProbeRecord, SignalAudit


class Command(BaseCommand):
    help = "Demonstrate Django signal execution, thread, and transaction semantics."

    def add_arguments(self, parser):
        parser.add_argument(
            "--case",
            choices=("sync", "thread", "transaction", "all"),
            default="all",
        )

    def handle(self, *args, **options):
        case = options["case"]
        if case in ("sync", "all"):
            self.demonstrate_sync()
        if case in ("thread", "all"):
            self.demonstrate_thread()
        if case in ("transaction", "all"):
            self.demonstrate_transaction()

    def reset_tables(self):
        # Delete in FK-safe order; each demo starts with a clean slate.
        SignalAudit.objects.all().delete()
        ProbeRecord.objects.all().delete()

    def demonstrate_sync(self):
        self.reset_tables()
        self.stdout.write(self.style.MIGRATE_HEADING(
            "\nQUESTION 1 — Synchronous or asynchronous?"
        ))

        started = time.perf_counter()
        self.stdout.write("Caller: immediately before ProbeRecord.objects.create()")

        record = ProbeRecord.objects.create(
            name="sync-proof",
            delay_seconds=1.25,
        )

        elapsed = time.perf_counter() - started
        audit_exists = SignalAudit.objects.filter(probe=record).exists()

        self.stdout.write(f"Caller: create() returned after {elapsed:.2f}s")
        self.stdout.write(f"Receiver's database side-effect exists: {audit_exists}")
        self.stdout.write(
            "Conclusion: the synchronous receiver (including its 1.25s delay) "
            "finished before objects.create() returned."
        )

    def demonstrate_thread(self):
        self.reset_tables()
        self.stdout.write(self.style.MIGRATE_HEADING(
            "\nQUESTION 2 — Same thread or different thread?"
        ))

        caller_thread = threading.current_thread()
        caller_id = caller_thread.ident

        record = ProbeRecord.objects.create(name="thread-proof")
        audit = SignalAudit.objects.get(probe=record)

        self.stdout.write(
            f"Caller thread:   name={caller_thread.name!r}, ident={caller_id}"
        )
        self.stdout.write(
            "Receiver thread: "
            f"name={audit.receiver_thread_name!r}, ident={audit.receiver_thread_id}"
        )
        self.stdout.write(f"Thread IDs match: {caller_id == audit.receiver_thread_id}")
        self.stdout.write(
            "Conclusion: this ordinary synchronous receiver ran in the caller's thread."
        )

    def demonstrate_transaction(self):
        self.reset_tables()
        self.stdout.write(self.style.MIGRATE_HEADING(
            "\nQUESTION 3 — Same database transaction?"
        ))

        record_id = None
        try:
            with transaction.atomic():
                record = ProbeRecord.objects.create(name="transaction-proof")
                record_id = record.pk

                # post_save has already run and inserted SignalAudit here.
                audit_inside_atomic = SignalAudit.objects.filter(
                    probe_id=record_id
                ).exists()
                self.stdout.write(
                    f"Inside atomic(): receiver-created audit exists = "
                    f"{audit_inside_atomic}"
                )

                # Simulate a later failure in the caller's business operation.
                raise RuntimeError("Intentional rollback for demonstration")
        except RuntimeError as exc:
            self.stdout.write(f"Caller caught: {exc}")

        parent_exists = ProbeRecord.objects.filter(pk=record_id).exists()
        audit_exists = SignalAudit.objects.filter(probe_id=record_id).exists()

        self.stdout.write(f"Parent row exists after rollback: {parent_exists}")
        self.stdout.write(f"Receiver-created audit exists after rollback: {audit_exists}")
        self.stdout.write(
            "Conclusion: both writes were rolled back because the receiver's "
            "database write used the same database connection/transaction."
        )
        self.stdout.write(
            "Scope note: this proves the behavior when the caller is inside "
            "transaction.atomic(). In autocommit mode, there is no enclosing "
            "caller transaction to join."
        )
