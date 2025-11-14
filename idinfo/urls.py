from django.urls import path
from django.conf import settings
from . import views

app_name = 'idinfo'
urlpatterns = [
    path('', views.home),
]