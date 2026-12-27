from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("api/analyze/", views.analyze, name="analyze"),
    path("results/<uuid:pk>/", views.results, name="results"),
    path("results/<uuid:pk>/video/", views.user_video, name="user_video"),
    path("reference/<int:number>/", views.reference_video, name="reference_video"),
]
