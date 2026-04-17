from django.urls import path
from . import views

urlpatterns = [
    path('', views.home),
    path('register/', views.register_view),
    path('login/', views.login_view),
    path('logout/', views.logout_view),
    path('book/', views.book_service),
    path('my-bookings/', views.my_bookings),
    path('admin-dashboard/', views.admin_dashboard),
    path('update-status/<int:id>/', views.update_status),
    path('download-bill/<int:id>/', views.download_bill),
]