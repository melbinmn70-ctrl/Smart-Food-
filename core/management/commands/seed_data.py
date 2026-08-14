"""
Management command to seed demo data for SmartFood.
Run: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from core.models import *


CATEGORIES = [
    ('Breakfast', '🌅', 'Start your day deliciously'),
    ('Lunch', '☀️', 'Wholesome midday meals'),
    ('Dinner', '🌙', 'Satisfying evening meals'),
    ('Snacks', '🍿', 'Light bites anytime'),
    ('Beverages', '🥤', 'Refreshing drinks'),
    ('Desserts', '🍰', 'Sweet treats'),
]

FOODS = [
    # Breakfast
    ('Masala Dosa', 'Breakfast', 'Crispy rice crepe with spiced potato filling and chutneys', 79, True, True, True, 'morning', 15, 250,
     'https://images.unsplash.com/photo-1630383249896-424e482df921?w=500&q=80', 4.8, 320),
    ('Idli Sambar', 'Breakfast', 'Fluffy steamed rice cakes with lentil vegetable stew', 59, True, True, False, 'morning', 10, 180,
     'https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=500&q=80', 4.6, 280),
    ('Poha', 'Breakfast', 'Flattened rice with onions, peanuts and spices', 49, True, False, False, 'morning', 10, 200,
     'https://images.unsplash.com/photo-1567337710282-00832b415979?w=500&q=80', 4.4, 210),
    ('Upma', 'Breakfast', 'Savory semolina porridge with vegetables', 55, True, False, False, 'morning', 12, 220,
     'https://images.unsplash.com/photo-1565557623262-b51c2513a641?w=500&q=80', 4.3, 190),
    # Lunch
    ('Chicken Biryani', 'Lunch', 'Aromatic basmati rice with spiced chicken, slow-cooked to perfection', 199, False, True, True, 'afternoon', 30, 650,
     'https://images.unsplash.com/photo-1563379926898-05f4575a45d8?w=500&q=80', 4.9, 890),
    ('Veg Thali', 'Lunch', 'Complete meal with dal, sabzi, roti, rice, and dessert', 149, True, True, False, 'afternoon', 20, 700,
     'https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=500&q=80', 4.7, 620),
    ('Paneer Butter Masala', 'Lunch', 'Rich and creamy cottage cheese in tomato-based gravy', 169, True, True, True, 'all', 20, 480,
     'https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=500&q=80', 4.8, 540),
    ('Dal Makhani', 'Lunch', 'Slow-cooked black lentils in buttery tomato gravy', 139, True, False, False, 'afternoon', 25, 420,
     'https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=500&q=80', 4.6, 380),
    # Dinner
    ('Chicken Shawarma', 'Dinner', 'Grilled chicken wrap with garlic sauce and fresh veggies', 129, False, True, True, 'night', 15, 520,
     'https://images.unsplash.com/photo-1529006557810-274b9b2fc783?w=500&q=80', 4.7, 650),
    ('Margherita Pizza', 'Dinner', 'Classic pizza with tomato sauce, mozzarella and fresh basil', 249, True, True, True, 'night', 25, 800,
     'https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?w=500&q=80', 4.8, 920),
    ('Butter Chicken', 'Dinner', 'Tender chicken in rich, creamy tomato-butter sauce', 219, False, True, True, 'night', 30, 580,
     'https://images.unsplash.com/photo-1588166524941-3bf61a9c41db?w=500&q=80', 4.9, 760),
    ('Mutton Rogan Josh', 'Dinner', 'Kashmiri slow-cooked mutton curry with aromatic spices', 299, False, False, False, 'night', 40, 620,
     'https://images.unsplash.com/photo-1547592180-85f173990554?w=500&q=80', 4.7, 480),
    # Snacks
    ('Samosa', 'Snacks', 'Crispy pastry filled with spiced potatoes and peas', 25, True, True, True, 'evening', 5, 180,
     'https://images.unsplash.com/photo-1601050690597-df0568f70950?w=500&q=80', 4.5, 520),
    ('Vada Pav', 'Snacks', 'Mumbai\'s street food with spicy potato fritter in bread', 35, True, True, True, 'evening', 8, 320,
     'https://images.unsplash.com/photo-1606491956689-2ea866880c84?w=500&q=80', 4.8, 680),
    ('Pani Puri', 'Snacks', 'Crispy hollow puris filled with tangy spiced water', 59, True, False, True, 'evening', 5, 150,
     'https://images.unsplash.com/photo-1606491956689-2ea866880c84?w=500&q=80', 4.9, 420),
    ('French Fries', 'Snacks', 'Golden crispy fries with seasoning and dipping sauce', 89, True, True, True, 'all', 10, 380,
     'https://images.unsplash.com/photo-1573080496219-bb080dd4f877?w=500&q=80', 4.4, 340),
    # Beverages
    ('Masala Chai', 'Beverages', 'Authentic Indian spiced tea with ginger and cardamom', 29, True, True, True, 'morning', 5, 120,
     'https://images.unsplash.com/photo-1556679343-c7306c1976bc?w=500&q=80', 4.7, 280),
    ('Mango Lassi', 'Beverages', 'Thick creamy yogurt drink with Alphonso mangoes', 79, True, True, False, 'afternoon', 5, 280,
     'https://images.unsplash.com/photo-1553361371-9b22f78e8b1d?w=500&q=80', 4.8, 190),
    ('Cold Coffee', 'Beverages', 'Chilled blended coffee with milk and ice cream', 99, True, True, False, 'all', 5, 260,
     'https://images.unsplash.com/photo-1461023058943-07fcbe16d735?w=500&q=80', 4.6, 160),
    ('Fresh Lime Soda', 'Beverages', 'Refreshing lime soda with mint and black salt', 49, True, False, True, 'all', 3, 80,
     'https://images.unsplash.com/photo-1544145945-f90425340c7e?w=500&q=80', 4.5, 220),
    # Desserts
    ('Gulab Jamun', 'Desserts', 'Soft milk-solid dumplings soaked in rose-cardamom syrup', 69, True, True, True, 'all', 5, 350,
     'https://images.unsplash.com/photo-1598511796432-32a41b545555?w=500&q=80', 4.8, 180),
    ('Chocolate Brownie', 'Desserts', 'Warm fudgy brownie with chocolate chips and vanilla ice cream', 129, True, True, False, 'all', 5, 480,
     'https://images.unsplash.com/photo-1564355808539-22fda35bed7e?w=500&q=80', 4.7, 220),
    ('Kulfi Falooda', 'Desserts', 'Traditional Indian ice cream with vermicelli and rose syrup', 89, True, False, True, 'all', 5, 320,
     'https://images.unsplash.com/photo-1560008581-09826d1de69e?w=500&q=80', 4.9, 150),
]

COUPONS = [
    ('WELCOME20', 'percentage', 20, 0, 500, 'Welcome 20% off'),
    ('SAVE50', 'flat', 50, 299, 200, 'Flat ₹50 off on ₹299+'),
    ('FREEDEL', 'free_delivery', 0, 150, 300, 'Free delivery on ₹150+'),
    ('FIRST10', 'percentage', 10, 0, 1000, '10% off for everyone'),
]


class Command(BaseCommand):
    help = 'Seed demo data for SmartFood'

    def handle(self, *args, **kwargs):
        self.stdout.write('🌱 Seeding SmartFood demo data...')

        # Admin user
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser('admin', 'admin@smartfood.com', 'admin123')
            admin.first_name = 'Admin'
            admin.last_name = 'User'
            admin.save()
            UserProfile.objects.create(user=admin, phone='9876543210')
            self.stdout.write('  ✓ Admin user created (admin / admin123)')

        # Demo users
        for i in range(1, 4):
            uname = f'user{i}'
            if not User.objects.filter(username=uname).exists():
                u = User.objects.create_user(uname, f'{uname}@example.com', 'password123')
                u.first_name = ['Priya', 'Rahul', 'Ananya'][i-1]
                u.last_name = ['Sharma', 'Verma', 'Singh'][i-1]
                u.save()
                UserProfile.objects.create(user=u, phone=f'98765432{i}0',
                    address=f'Flat {i}0{i}, Green Park, Bangalore')
        self.stdout.write('  ✓ Demo users created (user1/user2/user3 : password123)')

        # Categories
        cat_map = {}
        for name, icon, desc in CATEGORIES:
            cat, _ = FoodCategory.objects.get_or_create(name=name, defaults={'icon': icon, 'description': desc})
            cat_map[name] = cat
        self.stdout.write(f'  ✓ {len(CATEGORIES)} categories created')

        # Foods
        count = 0
        for row in FOODS:
            name, cat_name, desc, price, is_veg, is_featured, is_trending, slot, prep, cals, img, rating, reviews = row
            if not FoodItem.objects.filter(name=name).exists():
                FoodItem.objects.create(
                    name=name, category=cat_map[cat_name], description=desc,
                    price=price, is_veg=is_veg, is_featured=is_featured,
                    is_trending=is_trending, time_slot=slot, prep_time=prep,
                    calories=cals, image_url=img, rating=rating, review_count=reviews,
                )
                count += 1
        self.stdout.write(f'  ✓ {count} food items created')

        # Coupons
        for code, ctype, val, min_amt, max_uses, desc in COUPONS:
            Coupon.objects.get_or_create(code=code, defaults={
                'coupon_type': ctype, 'discount_value': val,
                'min_order_amount': min_amt, 'max_uses': max_uses,
                'valid_to': timezone.now() + timedelta(days=365),
                'description': desc,
            })
        self.stdout.write(f'  ✓ {len(COUPONS)} coupons created')

        # Demo orders for user1
        user1 = User.objects.filter(username='user1').first()
        if user1 and not Order.objects.filter(user=user1).exists():
            items_qs = FoodItem.objects.all()[:4]
            for status in ['delivered', 'delivered', 'preparing']:
                import random, string as st
                oid = 'SF' + ''.join(random.choices(st.digits, k=8))
                subtotal = sum(i.price for i in items_qs[:2])
                gst = round(subtotal * 5 / 100, 2)
                total = subtotal + gst
                order = Order.objects.create(
                    user=user1, order_id=oid, status=status,
                    delivery_address='Flat 101, Green Park, Bangalore',
                    subtotal=subtotal, gst=gst, delivery_charge=0,
                    total_amount=total, payment_method='upi', payment_status=True,
                )
                for food in items_qs[:2]:
                    OrderItem.objects.create(order=order, food_item=food, quantity=1, unit_price=food.price)
            self.stdout.write('  ✓ Demo orders created')

        self.stdout.write(self.style.SUCCESS('\n✅ Demo data seeded successfully!'))
        self.stdout.write('\n📋 Login credentials:')
        self.stdout.write('   Admin:  admin / admin123  → /admin-panel/')
        self.stdout.write('   User:   user1 / password123')
        self.stdout.write('\n🚀 Run: python manage.py runserver')
