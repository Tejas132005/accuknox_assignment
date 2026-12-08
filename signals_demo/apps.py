from django.apps import AppConfig


class SignalsDemoConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "signals_demo"

    def ready(self):
        # Importing here ensures receivers are registered once the app registry is ready.
        from . import signals  # noqa: F401
