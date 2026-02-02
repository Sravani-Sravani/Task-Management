from django.urls import path,include
from adminmodule  import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
     path("adminhome/",views.adminhome,name="adminhome"),
     path("viewusers/",views.viewusers,name="viewusers"),
      path("user_dashboard/<str:username>/", views.user_dashboard, name="user_dashboard"),\
     # path("",include("tm.urls")),
]