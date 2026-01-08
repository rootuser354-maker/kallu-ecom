from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from extensions import db
from models import User, Product, Order

admin_bp = Blueprint('admin', __name__)

@admin_bp.before_request
@login_required
def require_admin():
    if not current_user.is_admin:
        flash('Access denied. Admin only.', 'danger')
        return redirect(url_for('customer.home'))

@admin_bp.route('/dashboard')
def dashboard():
    stats = {
        'users': User.query.count(),
        'orders': Order.query.count(),
        'products': Product.query.count()
    }
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(5).all()
    return render_template('admin/dashboard.html', stats=stats, recent_orders=recent_orders)

@admin_bp.route('/products')
def inventory():
    products = Product.query.all()
    return render_template('admin/inventory.html', products=products) # Renamed template var

@admin_bp.route('/products/add', methods=['POST'])
def add_product():
    name = request.form.get('name')
    category = request.form.get('category')
    price = request.form.get('price')
    unit = request.form.get('unit')
    stock = request.form.get('stock_quantity')
    
    new_product = Product(
        name=name,
        category=category,
        price=float(price),
        unit=unit,
        stock_quantity=int(stock),
        image_url='https://placehold.co/400x300/f8f9fa/00AEEF?text=New+Item'
    )
    db.session.add(new_product)
    db.session.commit()
    flash('Product added successfully', 'success')
    return redirect(url_for('admin.inventory'))

@admin_bp.route('/orders')
def orders():
    all_orders = Order.query.order_by(Order.created_at.desc()).all()
    return render_template('admin/orders.html', orders=all_orders)

@admin_bp.route('/users')
def users():
    all_users = User.query.all()
    return render_template('admin/users.html', users=all_users)
