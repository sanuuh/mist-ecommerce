"""
URL configuration for Mist project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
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
from django.urls import path
from .import views

urlpatterns = [
    path('',views.index,name="index"),
    path('subcategory/<slug:slug>/',views.subcategory,name="subcategory"),
    path('product/<slug:slug>/',views.product,name='product'),
    path('product/<slug:slug>/<str:name>/',views.product_details,name='product_details'),
    path('register/',views.register,name="register"),
    path('login/',views.login,name="login"),
    path('account_settings/',views.account_settings,name='account_settings'),
    path('logout/',views.logout,name='logout'),
    path('cart/',views.view_cart,name='cart'),
    path('add-to-cart/<int:book_id>/', views.add_to_cart, name='add_to_cart'),
    path('increase/<int:item_id>/', views.increase_quantity, name='increase_quantity'),
    path('decrease/<int:item_id>/', views.decrease_quantity, name='decrease_quantity'),
    path('remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('subcategorysearch/',views.subcategorysearch,name='subcategorysearch'),
    path('wishlist/',views.view_wishlist,name='wishlist'),
    path('add-to-wishlist/<int:product_id>/', views.add_to_wishlist, name='add_to_wishlist'),
    path('remove-from-wishlist/<int:item_id>/', views.remove_from_wishlist, name='remove_from_wishlist')

]
