from django.urls import path
from django.contrib.auth import views as auth_views
from . import views, art

urlpatterns = [
    path('login/', auth_views.LoginView.as_view(template_name='Gadget3/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', views.register, name='register'),
    path('', views.home, name='home'),
    path('product/<int:pk>/', views.detail, name='detail'),
    path('cart/', views.cart, name='cart'),
    path('cart/add/<int:price_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('success/<int:order_id>/', views.success, name='success'),
    path('orders/', views.orders, name='orders'),
    path('pay/<int:order_id>/', views.upi_page, name='upi_page'),
    path('processing/<int:order_id>/', views.processing, name='processing'),
    path('help/', views.help_center, name='help'),
    path('compare/', views.compare, name='compare'),
    path('art/<int:pk>/<int:n>.svg', art.product_art, name='product_art'),
    path('brand/<str:name>.svg', art.brand_art, name='brand_art'),
    path('cat/<str:name>.svg', art.cat_art, name='cat_art'),
    path('banner/<str:name>.svg', art.banner_art, name='banner_art'),
    path('set-location/', views.set_location, name='set_location'),
    path('orders/cancel/<int:order_id>/', views.cancel_order, name='cancel_order'),
    path('set-location/', views.set_location, name='set_location'),
    path('help/', views.help_center, name='help'),
    path('dbcheck/', views.dbcheck, name='dbcheck'),
]