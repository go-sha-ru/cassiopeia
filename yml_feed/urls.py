from django.urls import path

from .views import YmlFeedView

urlpatterns = [
    path("yml-feed/", YmlFeedView.as_view(), name="yml-feed"),
]
