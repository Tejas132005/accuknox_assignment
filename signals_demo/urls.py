from django.urls import path
from . import views

urlpatterns = [
    path("run/<str:case>/", views.run_demo, name="run_signal_demo"),
]
