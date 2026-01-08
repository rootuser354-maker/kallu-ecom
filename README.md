# Zainab Mart

A premium online grocery store application built with Flask.

## Features
- **Modern UI**: Fresh, responsive design with glassmorphism and smooth animations.
- **Product Management**: Browse groceries by category (Fruits, Veg, Dairy, etc.).
- **Shopping Cart**: Session-based cart system using AJAX-like updates.
- **Stripe Payments**: Integrated checkout with Stripe.
- **Admin Dashboard**: Manage products, view orders and users.

## Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Environment Variables**
   Copy `.env.template` to `.env` and update your keys (Stripe, Secret Key).

3. **Initialize Database**
   Run the migration script to create the DB and seed initial data.
   ```bash
   python migrate_db.py
   ```
   (Type 'y' when prompted)

4. **Run the Application**
   ```bash
   python app.py
   ```
   Visit `http://localhost:5000`

## Admin Access
- **Email**: `admin@Easy Shop-store.com`
- **Password**: `admin123`
