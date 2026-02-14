from random import random

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import UserPassesTestMixin
from django.contrib.auth.models import User
from django.views.decorators.cache import cache_page
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse_lazy, reverse
from django.views import View
from django.views.generic import TemplateView, CreateView, ListView, UpdateView, DetailView

from .models import Profile
from .forms import ProfileForm, ProfileAboutView
from django.utils.translation import gettext_lazy as _, ngettext


class HelloWorldView(View):
    message = _("Welcome hello world")

    def get(self, request: HttpRequest) -> HttpResponse:
        items_str = request.GET.get("items") or 0
        items = int(items_str)
        product_line = ngettext(
            " {count} product",
           " {count} products",
            items,
        )
        product_line = product_line.format(count=items)
        return HttpResponse(f"<h1>{self.message}</h1>"
                            f"<h2>{product_line}</h2>")


def login_view(request: HttpRequest):
    if request.method == "GET":
        if request.user.is_authenticated:
            return redirect('/admin/')
        return render(request, 'myauth/login.html')
    username = request.POST["username"]
    password = request.POST["password"]

    user = authenticate(request, username=username, password=password)

    if user is not None:
        login(request, user)
        return redirect('/admin/')
    return render(request, 'myauth/login.html')


class LogoutPage(View):
    def get(self, request: HttpRequest):
        logout(request)
        return redirect('myauth:login')


def set_cookie(request:HttpRequest) -> HttpResponse:
    response = HttpResponse("Its cookie")
    response.set_cookie("foo", "bar", max_age=1000)
    return response

@cache_page(60 * 2)
def get_cookie(request: HttpRequest) -> HttpResponse:
    cookie_value = request.COOKIES.get("foo", "no cookie")
    return HttpResponse(f"Cookie: {cookie_value!r} + {random()}")


@permission_required('myauth.view_profile', raise_exception=True)
def set_session(request: HttpRequest) -> HttpResponse:
    request.session["cat"] = "qwerty"
    return HttpResponse("Session set!")


@login_required
def get_session(request: HttpRequest) -> HttpResponse:
    session_value = request.session.get("cat", "no session")
    return HttpResponse(f"Session: {session_value!r}")


class AboutMeView(TemplateView):
    template_name = "myauth/about-me.html"


@login_required
def about_me(request: HttpRequest):
    profile = request.user.profile
    if request.method == "POST":
        form = ProfileAboutView(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect(request.path)
    else:
        form = ProfileAboutView(instance=profile)
    return render(request, "myauth/about-me.html", {"form": form, "profile":profile})


class RegisterView(CreateView):
    form_class = UserCreationForm
    template_name = 'myauth/register.html'
    success_url = reverse_lazy('myauth:about-me')

    def form_valid(self, form):
        response = super().form_valid(form)

        Profile.objects.create(user = self.object)
        username = form.cleaned_data.get("username")
        password = form.cleaned_data.get("password1")

        user = authenticate(request=self.request,
                            username=username,
                            password=password,
                            )
        login(request=self.request, user=user)
        return response


class UserListView(ListView):
    template_name = "myauth/users-list.html"
    #queryset = User.objects.all()
    model = User
    context_object_name = "users"


class UserUpdateView(UserPassesTestMixin, UpdateView):

    def test_func(self):
        profile = self.get_object()
        user = self.request.user
        return user.is_staff or user == profile.user
        # return (self.request.user.pk == self.get_object().user.profile.pk
        #         or self.request.user.is_staff)
        # return (self.get_object().user.profile.pk == profile
        #         or self.request.user.is_staff)


    model = Profile
    form_class = ProfileForm
    template_name_suffix = "_update_form"


    def get_success_url(self):
        return reverse(
            "myauth:users_detail",
            kwargs={"pk": self.get_object().user.pk},
        )


class UserDetailsView(DetailView):
    template_name = "myauth/profile-details.html"
    model = Profile
    queryset = User.objects.select_related("profile")
    context_object_name = "user"


class FoobarView(View):
    def get(self, request: HttpRequest) -> JsonResponse:
        return JsonResponse({"foo":"bar", "spam": "eggs"})
