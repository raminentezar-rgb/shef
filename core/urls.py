from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from menu import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('orders.urls')),
    path('table/<int:table_number>/', views.menu_page, name='menu_page'),
    path('api/order/', views.api_order, name='api_order'),
    path('legal/<str:page_type>/', views.legal_page, name='legal_page'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
