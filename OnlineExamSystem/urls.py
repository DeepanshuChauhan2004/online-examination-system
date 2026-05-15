
from django.contrib import admin
from django.urls import path, include
from django.http import HttpResponse

#  Simple home view
def home_view(request):
    return HttpResponse("<h1>Welcome to the Online Examination System</h1><p>Please <a href='/users/login/'>Login here</a>.</p>")

urlpatterns = [
    path('', home_view), 
    path('admin/', admin.site.urls),
    path('users/', include('users.urls')),
    path('accounts/', include('django.contrib.auth.urls')),
    path('exams/', include('exams.urls')),


]
