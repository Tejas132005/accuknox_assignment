from django.http import JsonResponse, HttpResponseBadRequest
from django.core.management import call_command


def run_demo(request, case):
    """
    Small HTTP entry point. The management command contains the actual
    demonstrations and prints detailed evidence to the server console.
    """
    if request.method != "POST":
        return HttpResponseBadRequest("Use POST to execute a demonstration.")

    if case not in {"sync", "thread", "transaction", "all"}:
        return HttpResponseBadRequest("Unknown case.")

    call_command("verify_signals", case=case)
    return JsonResponse({
        "status": "completed",
        "case": case,
        "detail": "Inspect the Django server console for the measurements.",
    })
