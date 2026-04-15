from shop import views
from django.urls import path
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('api/products/', views.products_data, name='products_data'),
    path('', views.catalog_view, name='catalog'),  # ← catalog_view деп өзгерттік
    path('cart/', views.cart, name='cart'),
    path('add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('update/<int:item_id>/', views.update_quantity, name='update_quantity'),
    path('checkout/', views.checkout, name='checkout'),
    path('orders/', views.order_history, name='orders'),  # order_history view-мен сәйкес болу керек
    path('register/', views.register_view, name='register'),  # register_view
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('api/chatbot/', views.chatbot_response, name='chatbot'),  # views.chatbot_response
    path('admin/', admin.site.urls),  # admin қосу
    path('quiz/', views.quiz_view, name='quiz'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)