from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('', views.home_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),

    # Menu
    path('menu/', views.menu_view, name='menu'),

    # Cart
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/<int:item_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:item_id>/', views.update_cart, name='update_cart'),
    path('cart/apply-coupon/', views.apply_coupon, name='apply_coupon'),

    # Checkout
    path('checkout/', views.checkout_view, name='checkout'),
    path('order/success/<str:order_id>/', views.order_success_view, name='order_success'),
    path('order/receipt/<str:order_id>/', views.receipt_view, name='receipt'),
    path('orders/', views.my_orders, name='my_orders'),

    # Profile
    path('profile/', views.profile_view, name='profile'),

    # Wishlist
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/toggle/<int:item_id>/', views.toggle_wishlist, name='toggle_wishlist'),

    # Complaints
    path('complaint/', views.complaint_view, name='complaint'),
    path('my-complaints/', views.my_complaints, name='my_complaints'),

    # Admin Panel
    path('admin-panel/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-panel/orders/', views.admin_orders, name='admin_orders'),
    path('admin-panel/orders/update/<int:order_id>/', views.admin_update_order_status, name='admin_update_order_status'),
    path('admin-panel/food/', views.admin_food, name='admin_food'),
    path('admin-panel/food/add/', views.admin_food_add, name='admin_food_add'),
    path('admin-panel/food/delete/<int:item_id>/', views.admin_food_delete, name='admin_food_delete'),
    path('admin-panel/complaints/', views.admin_complaints, name='admin_complaints'),
    path('admin-panel/complaints/update/<int:complaint_id>/', views.admin_update_complaint, name='admin_update_complaint'),
    path('admin-panel/coupons/', views.admin_coupons, name='admin_coupons'),
    path('admin-panel/users/', views.admin_users, name='admin_users'),
]
