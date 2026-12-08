from django.urls import include, path

urlpatterns = [
    path("signals/", include("signals_demo.urls")),
]
