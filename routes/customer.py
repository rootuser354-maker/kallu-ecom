from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    current_app,
    session,
    jsonify
)
from flask_login import login_required, current_user
from extensions import db
from models import Product, Order
import stripe
import json

customer_bp = Blueprint("customer", __name__)

@customer_bp.route("/")
def home():
    featured_products = Product.query.filter_by(is_featured=True).limit(8).all()
    categories = db.session.query(Product.category).distinct().all()
    return render_template("customer/home.html", featured_products=featured_products, categories=[c[0] for c in categories])

@customer_bp.route("/shop")
def products():
    category = request.args.get("category")
    search_query = request.args.get("q")
    
    query = Product.query
    
    if category:
        query = query.filter_by(category=category)
        
    if search_query:
        query = query.filter(Product.name.ilike(f"%{search_query}%"))
        
    products_list = query.all()
    categories = db.session.query(Product.category).distinct().all()
    
    return render_template("customer/products.html", products=products_list, current_category=category, categories=[c[0] for c in categories])

@customer_bp.route("/product/<int:product_id>")
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    return render_template("customer/product_detail.html", product=product)

# --- Cart Logic using Session ---

@customer_bp.route("/cart/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    product = Product.query.get_or_404(product_id)
    quantity = int(request.form.get("quantity", 1))
    
    cart = session.get('cart', {})
    
    str_id = str(product_id)
    if str_id in cart:
        cart[str_id]['quantity'] += quantity
    else:
        cart[str_id] = {
            'name': product.name,
            'price': product.price,
            'image_url': product.image_url,
            'unit': product.unit,
            'quantity': quantity
        }
    
    session['cart'] = cart
    flash(f"Added {product.name} to cart!", "success")
    return redirect(request.referrer or url_for('customer.products'))

@customer_bp.route("/cart/update/<int:product_id>", methods=["POST"])
def update_cart(product_id):
    str_id = str(product_id)
    quantity = int(request.form.get("quantity", 1))
    cart = session.get('cart', {})
    
    if str_id in cart:
        if quantity > 0:
            cart[str_id]['quantity'] = quantity
        else:
            del cart[str_id]
            
    session['cart'] = cart
    return redirect(url_for('customer.cart'))

@customer_bp.route("/cart/remove/<int:product_id>")
def remove_from_cart(product_id):
    str_id = str(product_id)
    cart = session.get('cart', {})
    
    if str_id in cart:
        del cart[str_id]
        session['cart'] = cart
        flash("Item removed from cart.", "info")
        
    return redirect(url_for('customer.cart'))

@customer_bp.route("/cart")
def cart():
    cart = session.get('cart', {})
    total_amount = sum(item['price'] * item['quantity'] for item in cart.values())
    return render_template("customer/cart.html", cart=cart, total_amount=total_amount)

@customer_bp.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    cart = session.get('cart', {})
    if not cart:
        flash("Your cart is empty.", "warning")
        return redirect(url_for('customer.products'))
        
    total_amount = sum(item['price'] * item['quantity'] for item in cart.values())
    
    if request.method == "POST":
        stripe.api_key = current_app.config.get("STRIPE_SECRET_KEY")
        
        # Create Stripe Line Items
        line_items = []
        for pid, item in cart.items():
            line_items.append({
                'price_data': {
                    'currency': 'inr',
                    'product_data': {
                        'name': item['name'],
                    },
                    'unit_amount': int(item['price'] * 100),
                },
                'quantity': item['quantity'],
            })
            
        try:
            checkout_session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=line_items,
                mode='payment',
                success_url=url_for('customer.order_success', _external=True) + '?session_id={CHECKOUT_SESSION_ID}',
                cancel_url=url_for('customer.cart', _external=True),
                metadata={
                    "user_id": current_user.id,
                    "address": request.form.get("address")
                }
            )
            
            # Create Order in DB (Pending)
            order_items_list = []
            for pid, item in cart.items():
                order_items_list.append({
                    "product_id": pid,
                    "name": item['name'],
                    "price": item['price'],
                    "quantity": item['quantity'],
                    "total": item['price'] * item['quantity']
                })
            
            new_order = Order(
                user_id=current_user.id,
                total_amount=total_amount,
                stripe_session_id=checkout_session.id,
                payment_status="created",
                shipping_address=request.form.get("address"),
                order_items=order_items_list # Storing JSON
            )
            
            db.session.add(new_order)
            db.session.commit()
            
            return render_template(
                "customer/checkout.html",
                cart=cart,
                total_amount=total_amount,
                checkout_session_id=checkout_session.id,
                stripe_public_key=current_app.config.get("STRIPE_PUBLIC_KEY")
            )
            
        except Exception as e:
            flash(f"Error initializing payment: {e}", "danger")
            return redirect(url_for('customer.cart'))

    return render_template("customer/checkout.html", cart=cart, total_amount=total_amount, stripe_public_key=current_app.config.get("STRIPE_PUBLIC_KEY"))

@customer_bp.route("/order-success")
@login_required
def order_success():
    session_id = request.args.get('session_id')
    if session_id:
        order = Order.query.filter_by(stripe_session_id=session_id).first()
        if order:
            if order.payment_status != 'paid':
                order.payment_status = 'paid'
                order.order_status = 'processing'
                try:
                    db.session.commit()
                    # Clear Cart
                    session.pop('cart', None)
                    flash("Payment successful! Your order has been placed.", "success")
                except Exception as e:
                    db.session.rollback()
                    flash("Payment processed but error updating order. Contact support.", "warning")
            return render_template("customer/order_success.html", order=order)
            
    return redirect(url_for('customer.home'))

@customer_bp.route("/profile")
@login_required
def profile():
    my_orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template("customer/profile.html", orders=my_orders)
