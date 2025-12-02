from app import create_app, db
from app.models import User

app = create_app()

with app.app_context():
    if User.query.filter_by(email='admin@dailyshop.com').first():
        print("Admin user already exists.")
    else:
        admin = User(
            name='Admin User',
            email='admin@dailyshop.com',
            role='admin',
            is_active=True
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("Admin user created successfully.")
        print("Email: admin@dailyshop.com")
        print("Password: admin123")
