from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("admin/django_rq/", include("django_rq.urls")),
    path("", include("core.urls")),
]
