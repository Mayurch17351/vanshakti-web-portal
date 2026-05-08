"""
URL configuration for WebProject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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

from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
import webapp.views


urlpatterns = [
    path("", webapp.views.home),
    path("registration", webapp.views.registration, name="registration"),
    path("login", webapp.views.login,name="login"),
    path("add_plant", webapp.views.add_plant,name="add_plant"),
    path("my_plants", webapp.views.my_plants,name="my_plants"),
    path("verify_plant", webapp.views.verify_plant,name="verify_plant"),
    path("all_plants", webapp.views.all_plants,name="all_plants"),
    path("view_plants", webapp.views.view_plants,name="view_plants"),
    path("view_contributors", webapp.views.view_contributors,name="view_contributors"),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
