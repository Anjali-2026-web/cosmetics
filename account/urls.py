from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [

    # Welcome
    path('welcome/', views.welcome, name='welcome'),

    # Customer login page
    path('login/', views.login_page, name='login'),

    # Brand registration and login
    path('brand-register/',views.brand_register,name='brand_register'),

    path('brand-login/',views.brand_login,name='brand_login'),

    path(
        'brand-home/',
        views.brand_home,
        name='brand_home'
    ),

  path('user-register/', views.user_register, name='user_register'),
    path('user-login/', views.user_login, name='user_login'),
    path('user-home/', views.user_home, name='user_home'),
    path('user-logout/', views.custom_user_logout, name='user_logout'),
]