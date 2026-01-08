import os
from flask import Flask, render_template
from dotenv import load_dotenv
from extensions import db, login_manager, mail
from werkzeug.middleware.proxy_fix import ProxyFix

# Load environment variables
load_dotenv()

def create_app():
    app = Flask(__name__)
    
    # CRITICAL FIX: Handle reverse proxy for HTTPS on Render
    app.wsgi_app = ProxyFix(
        app.wsgi_app, 
        x_for=1, 
        x_proto=1, 
        x_host=1, 
        x_prefix=1
    )
    
    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev_key_secret_123')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///hello-kitty.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = 'static/uploads'
    app.config['SESSION_COOKIE_SECURE'] = True if os.environ.get('ENVIRONMENT') == 'production' else False
    
    # Force HTTPS in production
    app.config['PREFERRED_URL_SCHEME'] = 'https' if os.environ.get('ENVIRONMENT') == 'production' else 'http'
    
    # Session Configuration
    app.config['SESSION_COOKIE_NAME'] = 'hello-kitty_session'
    app.config['PERMANENT_SESSION_LIFETIME'] = 1800 

    # Payment Keys
    app.config['STRIPE_PUBLIC_KEY'] = os.environ.get('STRIPE_PUBLIC_KEY')
    app.config['STRIPE_SECRET_KEY'] = os.environ.get('STRIPE_SECRET_KEY')

    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    login_manager.login_view = 'auth.login'

    @login_manager.user_loader
    def load_user(user_id):
        from models import User
        return User.query.get(int(user_id))

    # Register Blueprints
    from routes.customer import customer_bp
    from routes.admin import admin_bp
    from routes.auth import auth_bp
    from routes.webhook import webhook_bp

    app.register_blueprint(customer_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(webhook_bp, url_prefix='/hooks')

    # Basic error handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('404.html'), 404

    # Create DB tables if they don't exist
    with app.app_context():
        import models
        db.create_all()
        # Seed data if needed
        from utils.seeder import seed_data
        seed_data()

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)