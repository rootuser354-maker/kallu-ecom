from extensions import db
from models import Product, User

def seed_data():
    if not User.query.filter_by(phone='+919999999999').first():
        admin = User(
            phone='+919999999999', 
            email='kalluadmin@gmail.com', 
            full_name='Vikas Admin', 
            is_admin=True
        )
        admin.set_password('admin123')
        db.session.add(admin)
    
    if Product.query.count() == 0:
        products = [
            Product(name='Hello Kitty Classic Plush (Pink)', category='Toys', price=1500.0, brand='Sanrio', stock_quantity=50, unit='piece', image_url='https://images.unsplash.com/photo-1596461404969-9ae70f2830c1?auto=format&fit=crop&q=80&w=800', is_featured=True, description='The iconic Hello Kitty plush in her favorite pink dress.'),
            Product(name='Hello Kitty Mini Backpack', category='Accessories', price=2200.0, brand='Loungefly', stock_quantity=30, unit='piece', image_url='https://images.unsplash.com/photo-1581605405669-fcdf81165afa?auto=format&fit=crop&q=80&w=800', is_featured=True),
            Product(name='Hello Kitty Bento Box', category='Home', price=850.0, brand='Sanrio', stock_quantity=100, unit='piece', image_url='https://images.unsplash.com/photo-1628151015968-3a4429e9ef04?auto=format&fit=crop&q=80&w=800'),
            Product(name='Hello Kitty Hair Clips Set', category='Accessories', price=350.0, brand='Sanrio', stock_quantity=200, unit='set', image_url='https://images.unsplash.com/photo-1629367494173-c78a56567876?auto=format&fit=crop&q=80&w=800'),
            Product(name='Hello Kitty Graphic T-Shirt', category='Apparel', price=999.0, brand='Uniqlo', stock_quantity=60, unit='piece', image_url='https://images.unsplash.com/photo-1554568218-0f1715e72254?auto=format&fit=crop&q=80&w=800', is_featured=True),
            Product(name='Hello Kitty Makeup Brush Set', category='Beauty', price=1800.0, brand='Sephora x HelloKitty', stock_quantity=40, unit='set', image_url='https://images.unsplash.com/photo-1596462502278-27bfdd403348?auto=format&fit=crop&q=80&w=800'),
            Product(name='Hello Kitty Ceramic Mug', category='Home', price=500.0, brand='Sanrio', stock_quantity=80, unit='piece', image_url='https://images.unsplash.com/photo-1577937927133-66ef06acdf18?auto=format&fit=crop&q=80&w=800'),
            Product(name='Hello Kitty Sticker Pack', category='Stationery', price=150.0, brand='Sanrio', stock_quantity=300, unit='pack', image_url='https://images.unsplash.com/photo-1615486511484-92e172cc416d?auto=format&fit=crop&q=80&w=800'),
            Product(name='Hello Kitty Soft Blanket', category='Home', price=2500.0, brand='Sanrio', stock_quantity=20, unit='piece', image_url='https://images.unsplash.com/photo-1580582932707-520aed937b7b?auto=format&fit=crop&q=80&w=800'),
            Product(name='Hello Kitty Keychain', category='Accessories', price=250.0, brand='Sanrio', stock_quantity=150, unit='piece', image_url='https://images.unsplash.com/photo-1610419330959-1cb44a1be7d2?auto=format&fit=crop&q=80&w=800'),
        ]
        db.session.add_all(products)

    db.session.commit()