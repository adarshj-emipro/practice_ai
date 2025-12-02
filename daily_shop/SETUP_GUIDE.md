# Daily Shop - Complete Setup Guide

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Database Setup](#database-setup)
5. [Running the Application](#running-the-application)
6. [Creating Admin User](#creating-admin-user)
7. [Seeding Sample Data](#seeding-sample-data)
8. [Testing the Application](#testing-the-application)
9. [Deployment](#deployment)
10. [Troubleshooting](#troubleshooting)

---

## Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.8+** - [Download Python](https://www.python.org/downloads/)
- **pip** (Python package manager) - Usually comes with Python
- **Git** (optional, for cloning) - [Download Git](https://git-scm.com/)
- **Virtual Environment** (recommended)

---

## Installation

### Step 1: Clone or Download the Project

```bash
cd /home/adarshj/Downloads/DailyShop/daily_shop
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

**Required packages include:**
- Flask
- Flask-SQLAlchemy
- Flask-Login
- Flask-WTF
- Werkzeug

---

## Configuration

### Step 1: Set Environment Variables

Create a `.env` file in the project root (optional but recommended):

```bash
# .env file
SECRET_KEY=your-secret-key-here-change-this-in-production
DATABASE_URL=sqlite:///shop.db
FLASK_APP=run.py
FLASK_ENV=development
```

### Step 2: Update Configuration

Edit `config.py` if needed:

```python
class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///shop.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
```

---

## Database Setup

### Step 1: Initialize Database

The database will be created automatically on first run, but you can also create it manually:

```bash
python3 -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all(); print('Database created successfully!')"
```

### Step 2: Update Database Schema (if needed)

If you've made changes to models, run:

```bash
python3 update_db.py
```

---

## Running the Application

### Development Server

```bash
export FLASK_APP=run.py
flask run
```

Or simply:

```bash
python3 run.py
```

The application will be available at: **http://127.0.0.1:5000**

### Running on Custom Port

```bash
flask run --port 8000
```

### Running with Debug Mode

```bash
export FLASK_ENV=development
flask run
```

---

## Creating Admin User

### Method 1: Using the Script

```bash
python3 create_admin.py
```

This creates an admin user with:
- **Email:** admin@dailyshop.com
- **Password:** admin123

### Method 2: Manual Creation

```python
from app import create_app, db
from app.models import User

app = create_app()
with app.app_context():
    admin = User(
        email='admin@dailyshop.com',
        name='Admin User',
        role='admin',
        is_active=True
    )
    admin.set_password('admin123')
    db.session.add(admin)
    db.session.commit()
    print('Admin user created!')
```

---

## Seeding Sample Data

### Seed Categories and Brands

```bash
python3 seed_data.py
```

This will create:
- Sample categories (Electronics, Fashion, Home & Kitchen, etc.)
- Sample brands (Samsung, Apple, Nike, etc.)

### Add Sample Products (Optional)

You can add products through:
1. **Seller Panel** - Register as a seller and add products
2. **Admin Panel** - Login as admin and manage products

---

## Testing the Application

### 1. Customer Flow

1. **Register** - Go to `/register` and create a customer account
2. **Browse Products** - Visit homepage and product listing
3. **Add to Cart** - Add products to cart
4. **Checkout** - Complete checkout with COD or UPI payment
5. **View Orders** - Check order history

### 2. Seller Flow

1. **Register as Seller** - Create seller account with GST number
2. **Wait for Approval** - Admin must approve seller account
3. **Add Products** - Add products with details
4. **Manage Orders** - View and manage orders
5. **Dashboard** - Check sales statistics

### 3. Admin Flow

1. **Login** - Use admin credentials
2. **Dashboard** - View system statistics
3. **User Management** - Manage customers and sellers
4. **Product Management** - View all products
5. **Order Management** - Manage all orders
6. **Marketing** - Create coupons and banners

---

## Deployment

### Production Deployment (Using Gunicorn)

#### Step 1: Install Gunicorn

```bash
pip install gunicorn
```

#### Step 2: Run with Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:8000 run:app
```

- `-w 4`: 4 worker processes
- `-b 0.0.0.0:8000`: Bind to all interfaces on port 8000

### Using Nginx (Recommended for Production)

#### Step 1: Install Nginx

```bash
sudo apt-get install nginx
```

#### Step 2: Configure Nginx

Create `/etc/nginx/sites-available/dailyshop`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    location /static {
        alias /path/to/daily_shop/app/static;
    }
}
```

#### Step 3: Enable Site

```bash
sudo ln -s /etc/nginx/sites-available/dailyshop /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Using Systemd Service

Create `/etc/systemd/system/dailyshop.service`:

```ini
[Unit]
Description=Daily Shop Flask Application
After=network.target

[Service]
User=your-username
WorkingDirectory=/home/adarshj/Downloads/DailyShop/daily_shop
Environment="PATH=/home/adarshj/Downloads/DailyShop/daily_shop/venv/bin"
ExecStart=/home/adarshj/Downloads/DailyShop/daily_shop/venv/bin/gunicorn -w 4 -b 127.0.0.1:8000 run:app

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl enable dailyshop
sudo systemctl start dailyshop
sudo systemctl status dailyshop
```

---

## Troubleshooting

### Common Issues

#### 1. Database Not Found

**Error:** `sqlite3.OperationalError: no such table`

**Solution:**
```bash
python3 -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all()"
```

#### 2. Import Errors

**Error:** `ModuleNotFoundError: No module named 'flask'`

**Solution:**
```bash
# Make sure virtual environment is activated
source venv/bin/activate
pip install -r requirements.txt
```

#### 3. Port Already in Use

**Error:** `Address already in use`

**Solution:**
```bash
# Use different port
flask run --port 5001

# Or kill existing process
lsof -ti:5000 | xargs kill -9
```

#### 4. Static Files Not Loading

**Error:** 404 on CSS/JS files

**Solution:**
- Check `app/static/` directory exists
- Verify file paths in templates
- Clear browser cache

#### 5. Admin User Can't Login

**Solution:**
```bash
# Recreate admin user
python3 create_admin.py
```

---

## Project Structure

```
daily_shop/
├── app/
│   ├── __init__.py           # App factory
│   ├── models.py             # Database models
│   ├── admin/                # Admin blueprint
│   ├── auth/                 # Authentication blueprint
│   ├── customer/             # Customer blueprint
│   ├── seller/               # Seller blueprint
│   ├── static/               # Static files (CSS, JS, images)
│   └── templates/            # HTML templates
├── config.py                 # Configuration
├── run.py                    # Application entry point
├── requirements.txt          # Python dependencies
├── seed_data.py             # Database seeding script
├── create_admin.py          # Admin user creation
└── update_db.py             # Database update script
```

---

## Default Credentials

### Admin Account
- **Email:** admin@dailyshop.com
- **Password:** admin123

> ⚠️ **IMPORTANT:** Change the admin password immediately in production!

---

## Features Overview

### Customer Features
- User registration and login
- Product browsing and search
- Shopping cart management
- Wishlist functionality
- Multiple payment methods (COD, UPI)
- Order tracking
- Address management
- Review and ratings

### Seller Features
- Seller registration with approval workflow
- Product management (Add, Edit, Delete)
- Order management
- Sales dashboard
- Inventory tracking

### Admin Features
- User management (Customers & Sellers)
- Product oversight
- Order management
- Marketing tools (Coupons, Banners)
- System statistics
- Seller approval

---

## Security Recommendations

1. **Change Secret Key** - Use a strong, random secret key in production
2. **Use HTTPS** - Always use SSL/TLS in production
3. **Update Dependencies** - Regularly update packages for security patches
4. **Database Backups** - Implement regular backup strategy
5. **Environment Variables** - Never commit sensitive data to version control
6. **Input Validation** - All forms have CSRF protection enabled
7. **Password Hashing** - Werkzeug is used for secure password hashing

---

## Support & Documentation

For additional help:
- Check the code comments in each module
- Review the `walkthrough.md` artifact for feature testing
- Examine route files for API endpoints

---

## License

This project is for educational purposes.

---

**Last Updated:** December 2, 2025
