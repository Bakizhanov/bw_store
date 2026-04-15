from django.contrib import admin
from django.urls import path, include  # include керек app urls қосу үшін
from .views import quiz_view

urlpatterns = [
    path('admin/', admin.site.urls),    # <-- admin осында
    path('', include('core.urls')),     # core app маршрутары
    path('quiz/', quiz_view, name='quiz'),
]