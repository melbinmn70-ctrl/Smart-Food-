# 🍕 SmartFood — AI-Powered Food Ordering System

> Final Year BCA Project | Django + Bootstrap 5 | SQLite3

---

## 🚀 Quick Start

```bash
# 1. Navigate to project folder
cd smartfood

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run migrations
python manage.py migrate

# 4. Seed demo data (creates admin + sample food items + users)
python manage.py seed_data

# 5. Run the development server
python manage.py runserver
```

Then open: **http://127.0.0.1:8000**

---

## 🔑 Login Credentials

| Role  | Username | Password   | Access |
|-------|----------|------------|--------|
| Admin | `admin`  | `admin123` | Full admin panel at `/admin-panel/` |
| User  | `user1`  | `password123` | Regular user |
| User  | `user2`  | `password123` | Regular user |

---

## 🌟 Features

### Customer Features
- 🔐 **Authentication** — Signup / Login / Logout with session management
- 🏠 **Home Page** — Hero banner, categories, featured dishes, testimonials
- 🍽️ **Smart Menu** — Filter by category, search, sort by price/rating, veg-only filter
- ⏰ **Time-Based Suggestions** — Auto-recommends foods based on time of day
- 🤖 **AI Recommendations** — Personalized suggestions based on order history
- 🛒 **Cart System** — Add/remove/update items, GST calculation, coupon support
- 💳 **Checkout** — Address form, payment selection, order summary
- 📧 **Digital Receipt** — Printable invoice for every order
- ❤️ **Wishlist** — Save favourite items
- 📦 **Order Tracking** — View all past orders with status
- 💬 **Complaint System** — Submit complaints, track status, earn vouchers
- 👤 **Profile** — Edit personal info and delivery address

### Admin Features (at `/admin-panel/`)
- 📊 **Dashboard** — Revenue charts, order analytics, top-selling foods
- 📦 **Order Management** — Update order status (Pending → Delivering → Delivered)
- 🍽️ **Food Management** — Add / delete food items
- 💬 **Complaint Management** — Review, respond, auto-generate vouchers on approval
- 🏷️ **Coupon Management** — Create discount / cashback / free-delivery coupons
- 👥 **User Management** — View all registered users

---

## 📁 Project Structure

```
smartfood/
├── core/
│   ├── models.py          # All database models
│   ├── views.py           # All view logic
│   ├── urls.py            # URL routing
│   ├── admin.py           # Django admin config
│   └── management/
│       └── commands/
│           └── seed_data.py   # Demo data seeder
├── templates/
│   ├── base.html          # Base layout with navbar/footer
│   ├── home.html          # Landing page
│   ├── menu.html          # Food menu
│   ├── cart.html          # Shopping cart
│   ├── checkout.html      # Checkout page
│   ├── order_success.html # Order confirmation
│   ├── receipt.html       # Digital receipt
│   ├── my_orders.html     # Order history
│   ├── profile.html       # User profile
│   ├── wishlist.html      # Wishlist
│   ├── complaint.html     # Submit complaint
│   ├── my_complaints.html # View complaints
│   └── admin/
│       ├── base_admin.html    # Admin layout
│       ├── dashboard.html     # Analytics dashboard
│       ├── orders.html        # Order management
│       ├── food.html          # Food management
│       ├── complaints.html    # Complaint management
│       ├── coupons.html       # Coupon management
│       └── users.html         # User management
├── static/
│   ├── css/style.css      # Custom dark theme styles
│   └── js/main.js         # Cart AJAX, wishlist, animations
├── smartfood/
│   ├── settings.py
│   └── urls.py
├── requirements.txt
└── README.md
```

---

## 🎨 Design System

- **Theme:** Dark mode with Orange (#FF6B35) accent
- **Typography:** Poppins font family
- **UI Library:** Bootstrap 5.3
- **Charts:** Chart.js 4.4
- **Animations:** AOS (Animate on Scroll)
- **Icons:** Font Awesome 6.5
- **Effects:** Glassmorphism, smooth hover transitions

---

## 🔒 Security Features

- CSRF protection on all forms
- Password hashing (Django's PBKDF2)
- Login required decorators on protected views
- Staff-only admin panel with `@user_passes_test`
- Session security via Django middleware

---

Built with ❤️ for BCA Final Year Project
