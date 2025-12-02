from flask import Flask
from config import config
from .extensions import db, migrate, login_manager

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # Register Blueprints
    from .auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint, url_prefix='/auth')

    from .customer import customer as customer_blueprint
    app.register_blueprint(customer_blueprint)

    from .seller import seller as seller_blueprint
    app.register_blueprint(seller_blueprint, url_prefix='/seller')

    from .admin import admin as admin_blueprint
    app.register_blueprint(admin_blueprint, url_prefix='/admin')

    return app
