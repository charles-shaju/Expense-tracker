from django.urls import path
from . import views

urlpatterns = [
    path('register', views.register, name="register"),
    path('login', views.login_page, name="login"),
     path('logout', views.logout_user, name="logout"), # named login_page to avoid conflict with django's built-in login
]