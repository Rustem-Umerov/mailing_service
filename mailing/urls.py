from django.urls import path
from django.views.generic import TemplateView

app_name = "mailing"

urlpatterns = [
    path("", TemplateView.as_view(template_name="mailing/home.html"), name="home"),
]
