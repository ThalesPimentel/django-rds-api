from django.urls import path
from .views import health_check, item_list_create

urlpatterns = [
    path("health/", health_check, name="health_check"),
    path("items/", item_list_create, name="item_list_create"),
]