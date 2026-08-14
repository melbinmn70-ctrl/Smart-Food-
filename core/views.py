from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Sum, Count, Avg, Q
from datetime import datetime, timedelta
import json, random, string
from .models import *

# ─── Helpers ──────────────────────────────────────────────────────────────────
def get_cart_count(user):
    if user.is_authenticated:
        return Cart.objects.filter(user=user).aggregate(total=Sum('quantity'))['total'] or 0
    return 0

def get_time_slot():
    hour = datetime.now().hour
    if 5 <= hour < 11:
        return 'morning'
    elif 11 <= hour < 16:
        return 'afternoon'
    elif 16 <= hour < 20:
        return 'evening'
    else:
        return 'night'

def is_admin(user):
    return user.is_staff or user.is_superuser

# ─── Auth Views ───────────────────────────────────────────────────────────────
def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}! 🎉')
            return redirect(request.GET.get('next', 'home'))
        else:
            messages.error(request, 'Invalid credentials. Please try again.')
    return render(request, 'auth/login.html')

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
        elif User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered.')
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            names = full_name.split(' ', 1)
            user.first_name = names[0]
            user.last_name = names[1] if len(names) > 1 else ''
            user.save()
            UserProfile.objects.create(user=user, phone=phone)
            login(request, user)
            messages.success(request, 'Account created successfully! Welcome to SmartFood 🍕')
            return redirect('home')
    return render(request, 'auth/signup.html')

def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')

# ─── Home ─────────────────────────────────────────────────────────────────────
def home_view(request):
    categories = FoodCategory.objects.filter(is_active=True)
    featured_items = FoodItem.objects.filter(is_featured=True, is_available=True)[:8]
    trending_items = FoodItem.objects.filter(is_trending=True, is_available=True)[:6]
    time_slot = get_time_slot()
    time_based = FoodItem.objects.filter(
        Q(time_slot=time_slot) | Q(time_slot='all'), is_available=True
    )[:6]

    # AI Recommendations
    ai_recs = []
    if request.user.is_authenticated:
        ordered_items = OrderItem.objects.filter(
            order__user=request.user
        ).values('food_item__category').annotate(cnt=Count('id')).order_by('-cnt')
        if ordered_items:
            top_cat_id = ordered_items[0]['food_item__category']
            ai_recs = FoodItem.objects.filter(
                category_id=top_cat_id, is_available=True
            ).exclude(
                id__in=OrderItem.objects.filter(order__user=request.user).values('food_item')
            )[:6]
        if not ai_recs:
            ai_recs = FoodItem.objects.filter(is_featured=True, is_available=True).order_by('?')[:6]

    # Testimonials data
    testimonials = [
        {'name': 'Priya Sharma', 'comment': 'Amazing food quality and super fast delivery! Highly recommended.', 'rating': 5, 'avatar': 'PS'},
        {'name': 'Rahul Verma', 'comment': 'The AI recommendations are spot on! Always suggests exactly what I want.', 'rating': 5, 'avatar': 'RV'},
        {'name': 'Ananya Singh', 'comment': 'Love the app! Great UI and the food is always fresh and delicious.', 'rating': 4, 'avatar': 'AS'},
        {'name': 'Karthik Nair', 'comment': 'Best food ordering experience. The voucher system is amazing!', 'rating': 5, 'avatar': 'KN'},
    ]

    wishlist_ids = []
    if request.user.is_authenticated:
        wishlist_ids = list(Wishlist.objects.filter(user=request.user).values_list('food_item_id', flat=True))

    time_label = {
        'morning': '🌅 Good Morning! Start your day right',
        'afternoon': '☀️ Good Afternoon! Lunch time',
        'evening': '🌆 Good Evening! Snack time',
        'night': '🌙 Good Night! Late night cravings',
    }.get(time_slot, '')

    return render(request, 'home.html', {
        'categories': categories,
        'featured_items': featured_items,
        'trending_items': trending_items,
        'time_based': time_based,
        'time_slot': time_slot,
        'time_label': time_label,
        'ai_recs': ai_recs,
        'testimonials': testimonials,
        'wishlist_ids': wishlist_ids,
        'cart_count': get_cart_count(request.user),
    })

# ─── Menu ─────────────────────────────────────────────────────────────────────
def menu_view(request):
    categories = FoodCategory.objects.filter(is_active=True)
    items = FoodItem.objects.filter(is_available=True)
    cat_id = request.GET.get('category')
    search = request.GET.get('search', '')
    veg_only = request.GET.get('veg')
    sort_by = request.GET.get('sort', 'popular')

    if cat_id:
        items = items.filter(category_id=cat_id)
    if search:
        items = items.filter(Q(name__icontains=search) | Q(description__icontains=search))
    if veg_only:
        items = items.filter(is_veg=True)
    if sort_by == 'price_asc':
        items = items.order_by('price')
    elif sort_by == 'price_desc':
        items = items.order_by('-price')
    elif sort_by == 'rating':
        items = items.order_by('-rating')
    else:
        items = items.order_by('-rating', '-review_count')

    wishlist_ids = []
    if request.user.is_authenticated:
        wishlist_ids = list(Wishlist.objects.filter(user=request.user).values_list('food_item_id', flat=True))

    return render(request, 'menu.html', {
        'categories': categories,
        'items': items,
        'selected_cat': int(cat_id) if cat_id else None,
        'search': search,
        'sort_by': sort_by,
        'wishlist_ids': wishlist_ids,
        'cart_count': get_cart_count(request.user),
    })

# ─── Cart Views ───────────────────────────────────────────────────────────────
@login_required
def cart_view(request):
    cart_items = Cart.objects.filter(user=request.user).select_related('food_item')
    subtotal = sum(item.subtotal for item in cart_items)
    gst = (subtotal * Decimal('0.05')).quantize(Decimal('0.01'))
    delivery = 0 if subtotal >= 299 else 40
    total = subtotal + gst + delivery
    coupons = Coupon.objects.filter(is_active=True, valid_to__gte=timezone.now())

    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'gst': gst,
        'delivery': delivery,
        'total': total,
        'coupons': coupons,
        'cart_count': get_cart_count(request.user),
    })

@login_required
def add_to_cart(request, item_id):
    food = get_object_or_404(FoodItem, id=item_id)
    cart_item, created = Cart.objects.get_or_create(user=request.user, food_item=food)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'cart_count': get_cart_count(request.user)})
    messages.success(request, f'{food.name} added to cart!')
    return redirect(request.META.get('HTTP_REFERER', 'cart'))

@login_required
def remove_from_cart(request, item_id):
    Cart.objects.filter(user=request.user, food_item_id=item_id).delete()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'cart_count': get_cart_count(request.user)})
    return redirect('cart')

@login_required
def update_cart(request, item_id):
    qty = int(request.POST.get('quantity', 1))
    if qty <= 0:
        Cart.objects.filter(user=request.user, food_item_id=item_id).delete()
    else:
        Cart.objects.filter(user=request.user, food_item_id=item_id).update(quantity=qty)
    cart_items = Cart.objects.filter(user=request.user)
    subtotal = float(sum(i.subtotal for i in cart_items))
    gst = round(subtotal * 0.05, 2)
    delivery = 0 if subtotal >= 299 else 40
    return JsonResponse({'success': True, 'subtotal': subtotal, 'gst': gst, 'delivery': delivery,
                         'total': subtotal + gst + delivery, 'cart_count': get_cart_count(request.user)})

@login_required
def apply_coupon(request):
    code = request.POST.get('code', '').upper()
    try:
        coupon = Coupon.objects.get(code=code)
        if not coupon.is_valid:
            return JsonResponse({'success': False, 'message': 'Coupon expired or invalid.'})
        cart_items = Cart.objects.filter(user=request.user)
        subtotal = float(sum(i.subtotal for i in cart_items))
        if subtotal < float(coupon.min_order_amount):
            return JsonResponse({'success': False, 'message': f'Min order ₹{coupon.min_order_amount} required.'})
        if coupon.coupon_type == 'percentage':
            discount = round(subtotal * float(coupon.discount_value) / 100, 2)
        elif coupon.coupon_type == 'flat':
            discount = float(coupon.discount_value)
        else:
            discount = 40  # free delivery
        return JsonResponse({'success': True, 'discount': discount, 'message': f'Coupon applied! ₹{discount} off.'})
    except Coupon.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Invalid coupon code.'})

# ─── Checkout ─────────────────────────────────────────────────────────────────
@login_required
def checkout_view(request):
    cart_items = Cart.objects.filter(user=request.user).select_related('food_item')
    if not cart_items.exists():
        messages.warning(request, 'Your cart is empty.')
        return redirect('menu')

    subtotal = sum(item.subtotal for item in cart_items)
    gst = round(subtotal * Decimal('0.05'), 2)
    delivery = Decimal('0') if subtotal >= 299 else Decimal('40')

    if request.method == 'POST':
        address = request.POST.get('address')
        payment = request.POST.get('payment_method', 'cod')
        coupon_code = request.POST.get('coupon_code', '').upper()
        discount = Decimal('0')
        coupon_obj = None

        if coupon_code:
            try:
                coupon_obj = Coupon.objects.get(code=coupon_code)
                if coupon_obj.is_valid:
                    if coupon_obj.coupon_type == 'percentage':
                        discount = round(subtotal * coupon_obj.discount_value / 100, 2)
                    elif coupon_obj.coupon_type == 'flat':
                        discount = coupon_obj.discount_value
                    else:
                        delivery = Decimal('0')
                    coupon_obj.used_count += 1
                    coupon_obj.save()
            except Coupon.DoesNotExist:
                pass

        total = subtotal + gst + delivery - discount
        order = Order.objects.create(
            user=request.user,
            delivery_address=address,
            subtotal=subtotal,
            gst=gst,
            delivery_charge=delivery,
            discount=discount,
            total_amount=total,
            coupon=coupon_obj,
            payment_method=payment,
            payment_status=(payment != 'cod'),
            estimated_delivery=random.randint(25, 45),
        )
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                food_item=item.food_item,
                quantity=item.quantity,
                unit_price=item.food_item.price,
            )
        cart_items.delete()
        messages.success(request, f'Order #{order.order_id} placed successfully! 🎉')
        return redirect('order_success', order_id=order.order_id)

    profile = getattr(request.user, 'profile', None)
    return render(request, 'checkout.html', {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'gst': gst,
        'delivery': delivery,
        'total': subtotal + gst + delivery,
        'profile': profile,
        'cart_count': 0,
    })

# Need Decimal import
from decimal import Decimal

@login_required
def order_success_view(request, order_id):
    order = get_object_or_404(Order, order_id=order_id, user=request.user)
    return render(request, 'order_success.html', {'order': order, 'cart_count': 0})

@login_required
def receipt_view(request, order_id):
    order = get_object_or_404(Order, order_id=order_id, user=request.user)
    return render(request, 'receipt.html', {'order': order})

# ─── Orders ───────────────────────────────────────────────────────────────────
@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'my_orders.html', {'orders': orders, 'cart_count': get_cart_count(request.user)})

# ─── Profile ──────────────────────────────────────────────────────────────────
@login_required
def profile_view(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.email = request.POST.get('email', '')
        user.save()
        profile.phone = request.POST.get('phone', '')
        profile.address = request.POST.get('address', '')
        profile.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')
    return render(request, 'profile.html', {'profile': profile, 'cart_count': get_cart_count(request.user)})

# ─── Wishlist ─────────────────────────────────────────────────────────────────
@login_required
def toggle_wishlist(request, item_id):
    food = get_object_or_404(FoodItem, id=item_id)
    obj, created = Wishlist.objects.get_or_create(user=request.user, food_item=food)
    if not created:
        obj.delete()
        status = 'removed'
    else:
        status = 'added'
    return JsonResponse({'success': True, 'status': status, 'cart_count': get_cart_count(request.user)})

@login_required
def wishlist_view(request):
    items = Wishlist.objects.filter(user=request.user).select_related('food_item')
    return render(request, 'wishlist.html', {'items': items, 'cart_count': get_cart_count(request.user)})

# ─── Complaint ────────────────────────────────────────────────────────────────
@login_required
def complaint_view(request):
    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        order = None
        if order_id:
            try:
                order = Order.objects.get(order_id=order_id, user=request.user)
            except Order.DoesNotExist:
                pass
        Complaint.objects.create(
            user=request.user,
            order=order,
            issue_type=request.POST.get('issue_type'),
            subject=request.POST.get('subject'),
            description=request.POST.get('description'),
            rating=int(request.POST.get('rating', 3)),
        )
        messages.success(request, 'Your complaint has been submitted. We\'ll review it shortly.')
        return redirect('my_complaints')
    orders = Order.objects.filter(user=request.user).order_by('-created_at')[:10]
    return render(request, 'complaint.html', {'orders': orders, 'cart_count': get_cart_count(request.user)})

@login_required
def my_complaints(request):
    complaints = Complaint.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'my_complaints.html', {'complaints': complaints, 'cart_count': get_cart_count(request.user)})

# ─── Admin Dashboard ──────────────────────────────────────────────────────────
@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    today = timezone.now().date()
    total_users = User.objects.count()
    total_orders = Order.objects.count()
    total_revenue = Order.objects.filter(status='delivered').aggregate(r=Sum('total_amount'))['r'] or 0
    pending_complaints = Complaint.objects.filter(status='pending').count()

    # Daily orders last 7 days
    days = []
    day_orders = []
    day_revenue = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        cnt = Order.objects.filter(created_at__date=d).count()
        rev = Order.objects.filter(created_at__date=d, status='delivered').aggregate(r=Sum('total_amount'))['r'] or 0
        days.append(d.strftime('%b %d'))
        day_orders.append(cnt)
        day_revenue.append(float(rev))

    # Top foods
    top_foods = OrderItem.objects.values('food_item__name').annotate(
        total_qty=Sum('quantity')
    ).order_by('-total_qty')[:5]

    recent_orders = Order.objects.order_by('-created_at')[:10]
    recent_complaints = Complaint.objects.order_by('-created_at')[:5]

    return render(request, 'admin/dashboard.html', {
        'total_users': total_users,
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'pending_complaints': pending_complaints,
        'days': json.dumps(days),
        'day_orders': json.dumps(day_orders),
        'day_revenue': json.dumps(day_revenue),
        'top_foods': top_foods,
        'recent_orders': recent_orders,
        'recent_complaints': recent_complaints,
    })

@login_required
@user_passes_test(is_admin)
def admin_orders(request):
    orders = Order.objects.all().order_by('-created_at')
    return render(request, 'admin/orders.html', {'orders': orders})

@login_required
@user_passes_test(is_admin)
def admin_update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        order.status = request.POST.get('status')
        order.save()
        messages.success(request, f'Order #{order.order_id} status updated.')
    return redirect('admin_orders')

@login_required
@user_passes_test(is_admin)
def admin_food(request):
    items = FoodItem.objects.all().select_related('category')
    categories = FoodCategory.objects.all()
    return render(request, 'admin/food.html', {'items': items, 'categories': categories})

@login_required
@user_passes_test(is_admin)
def admin_food_add(request):
    if request.method == 'POST':
        FoodItem.objects.create(
            category_id=request.POST.get('category'),
            name=request.POST.get('name'),
            description=request.POST.get('description'),
            price=request.POST.get('price'),
            image_url=request.POST.get('image_url', ''),
            is_veg=request.POST.get('is_veg') == 'on',
            is_featured=request.POST.get('is_featured') == 'on',
            is_trending=request.POST.get('is_trending') == 'on',
            time_slot=request.POST.get('time_slot', 'all'),
            prep_time=request.POST.get('prep_time', 20),
            calories=request.POST.get('calories', 0),
            rating=request.POST.get('rating', 4.0),
        )
        messages.success(request, 'Food item added!')
    return redirect('admin_food')

@login_required
@user_passes_test(is_admin)
def admin_food_delete(request, item_id):
    FoodItem.objects.filter(id=item_id).delete()
    messages.success(request, 'Food item deleted.')
    return redirect('admin_food')

@login_required
@user_passes_test(is_admin)
def admin_complaints(request):
    complaints = Complaint.objects.all().order_by('-created_at')
    return render(request, 'admin/complaints.html', {'complaints': complaints})

@login_required
@user_passes_test(is_admin)
def admin_update_complaint(request, complaint_id):
    complaint = get_object_or_404(Complaint, id=complaint_id)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        complaint.status = new_status
        complaint.admin_response = request.POST.get('admin_response', '')
        # Auto-generate voucher if approved
        if new_status == 'approved' and not complaint.voucher_generated:
            code = 'VOUCHER' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
            coupon = Coupon.objects.create(
                code=code,
                coupon_type='percentage',
                discount_value=20,
                min_order_amount=0,
                max_uses=1,
                valid_to=timezone.now() + timedelta(days=30),
                description=f'Voucher for complaint #{complaint.id}',
            )
            complaint.voucher_generated = coupon
            messages.success(request, f'Voucher {code} generated for user!')
        complaint.save()
        messages.success(request, 'Complaint updated.')
    return redirect('admin_complaints')

@login_required
@user_passes_test(is_admin)
def admin_coupons(request):
    coupons = Coupon.objects.all().order_by('-id')
    if request.method == 'POST':
        Coupon.objects.create(
            code=request.POST.get('code').upper(),
            coupon_type=request.POST.get('coupon_type'),
            discount_value=request.POST.get('discount_value'),
            min_order_amount=request.POST.get('min_order_amount', 0),
            max_uses=request.POST.get('max_uses', 100),
            valid_to=request.POST.get('valid_to'),
            description=request.POST.get('description', ''),
        )
        messages.success(request, 'Coupon created!')
        return redirect('admin_coupons')
    return render(request, 'admin/coupons.html', {'coupons': coupons})

@login_required
@user_passes_test(is_admin)
def admin_users(request):
    users = User.objects.all().order_by('-date_joined')
    return render(request, 'admin/users.html', {'users': users})
