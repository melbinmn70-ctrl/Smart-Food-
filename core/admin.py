from django.contrib import admin
from .models import *

@admin.register(FoodCategory)
class FoodCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon', 'is_active']

@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'rating', 'is_available', 'is_featured']
    list_filter = ['category', 'is_available', 'is_featured', 'time_slot']
    search_fields = ['name']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_id', 'user', 'status', 'total_amount', 'created_at']
    list_filter = ['status', 'payment_method']

@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ['user', 'issue_type', 'status', 'created_at']
    list_filter = ['status', 'issue_type']

@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ['code', 'coupon_type', 'discount_value', 'is_active', 'used_count']

admin.site.register(UserProfile)
admin.site.register(Cart)
admin.site.register(OrderItem)
admin.site.register(Wishlist)
admin.site.register(Review)
