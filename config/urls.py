from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from events import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("accounts/signup/", views.signup, name="signup"),
    path("", views.home, name="home"),
    path("events/new/", views.create_event, name="create_event"),
    path("events/<int:pk>/", views.event_detail, name="event_detail"),
    path("events/<int:pk>/register/", views.register_event, name="register_event"),
    path("events/<int:pk>/cancel/", views.cancel_registration, name="cancel_registration"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
