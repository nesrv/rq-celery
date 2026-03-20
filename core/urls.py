from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("status/<str:job_id>/", views.status, name="status"),
]