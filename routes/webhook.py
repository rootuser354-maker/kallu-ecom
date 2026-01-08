from flask import Blueprint, request, jsonify, current_app
from extensions import db
from models import Order
import stripe

webhook_bp = Blueprint('webhook', __name__)

@webhook_bp.route('/stripe', methods=['POST'])
def stripe_webhook():
    payload = request.get_data(as_text=True)
    # sig_header = request.headers.get('Stripe-Signature') # Unused in simple mode
    
    event = None

    try:
        event = request.json
    except ValueError as e:
        return jsonify({'status': 'error', 'message': 'Invalid payload'}), 400

    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        
        stripe_session_id = session.get('id')
        payment_intent_id = session.get('payment_intent')
        
        print(f"WEBHOOK: Processing payment for Session ID: {stripe_session_id}")

        # Update Order Status
        order = Order.query.filter_by(stripe_session_id=stripe_session_id).first()
        if order:
            order.payment_status = 'paid'
            order.order_status = 'processing'
            order.stripe_payment_intent_id = payment_intent_id
            print(f"WEBHOOK: Order {order.id} marked as PAID.")
            
            # Decrease stock (Simple implementation)
            if order.order_items:
                from models import Product
                for item in order.order_items:
                    product = Product.query.get(item['product_id'])
                    if product:
                        product.stock_quantity -= item['quantity']

            try:
                db.session.commit()
                print("WEBHOOK: Transaction committed successfully.")
            except Exception as e:
                db.session.rollback()
                print(f"WEBHOOK ERROR: {e}")
                return jsonify({'status': 'error', 'message': str(e)}), 500
        else:
            print(f"WEBHOOK WARNING: Order not found for Session ID {stripe_session_id}")
            
    return jsonify({'status': 'ok'})