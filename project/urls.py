from django.contrib import admin
from django.urls import path, include
from django.http import HttpResponse

urlpatterns = [
    path('', lambda request: HttpResponse("Backend is running successfully!")),  # homepage
    path('api/', include('core.urls')),  # include your app URLs under /api/
    path('admin/', admin.site.urls),
]
