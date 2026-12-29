from django.urls import path

from . import views

urlpatterns = [
    path("health/", views.health),
    path("auth/register/", views.register),
    path("auth/login/", views.login),
    path("auth/refresh/", views.refresh),
    path("auth/logout/", views.logout),
    path("auth/me/", views.me),
    path("posts/", views.post_list),
    path("posts/<int:pk>/", views.post_detail),
]