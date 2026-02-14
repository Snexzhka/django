from django.contrib.auth.views import LoginView
from django.urls import path


from .views import (
    get_cookie,
    set_cookie,
    set_session,
    get_session,
    LogoutPage,
    AboutMeView,
    RegisterView,
    UserListView,
    UserUpdateView,
    UserDetailsView,
    about_me,
    FoobarView,
    HelloWorldView,
)

app_name = "myauth"

urlpatterns = [
    # path("login/", login_view, name="login"),
    path(
        "login/",
        LoginView.as_view(
            template_name="myauth/login.html",
            redirect_authenticated_user=True,
        ),
        name="login",
    ),
    # path("logout/", logout_view, name="logout"),
    path("logout/", LogoutPage.as_view(), name="logout"),
    #path("about-me/", AboutMeView.as_view(), name="about-me"),
    path("about-me/", about_me, name="about-me"),
    path("register/", RegisterView.as_view(), name="register"),
    path("users/<int:pk>/", UserDetailsView.as_view(), name="users_detail"),
    path("users/", UserListView.as_view(), name="users-list"),
    path("users/<int:pk>/update/", UserUpdateView.as_view(), name="user-update"),

    path("cookie/get/", get_cookie, name="cookie-get"),
    path("cookie/set/", set_cookie, name="cookie-set"),

    path("session/set/", set_session, name="session-set"),
    path("session/get/", get_session, name="session-get"),

    path("foo-bar/", FoobarView.as_view(), name="foo-bar"),
    path("hello/", HelloWorldView.as_view(), name="hello"),
]
