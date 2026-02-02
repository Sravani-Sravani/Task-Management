"""
URL configuration for tm project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin

from . import views
from django.urls import path,include
urlpatterns = [
    path('admin/', admin.site.urls),
    path("",views.indexhomeview,name="indexhome"),
    path("about/",views.aboutview,name="about"),
    path("contact/",views.contactview,name="contact"),
    path("login/",views.loginview,name="login"),
    path("register/",views.registerview,name="register"),
    path("registerdbview/", views.registerdbview, name="registerdbview"),
    path("logincheck/", views.logincheck, name="logincheck"),
    path("contactdbview/", views.contactdbview, name="contactdbview"),
    path("",include("adminmodule.urls")),
    path("",include("usermodule.urls")),
]