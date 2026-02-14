from django.urls import path

from .views import hello_api, GroupApiView


app_name = 'apiapp'

urlpatterns = [
    path("hello/", hello_api, name="hello-api"),
    path("group/", GroupApiView.as_view(), name="groups-api"),
]