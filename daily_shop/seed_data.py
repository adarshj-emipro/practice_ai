from app import create_app, db
from app.models import Category, Brand

app = create_app()

def seed_data():
    with app.app_context():
        # Categories
        electronics = Category(name='Electronics')
        fashion = Category(name='Fashion')
        home = Category(name='Home & Living')
        
        db.session.add_all([electronics, fashion, home])
        db.session.commit()
        
        # Subcategories
        mobiles = Category(name='Mobiles', parent_id=electronics.id)
        laptops = Category(name='Laptops', parent_id=electronics.id)
        men = Category(name='Men', parent_id=fashion.id)
        women = Category(name='Women', parent_id=fashion.id)
        
        db.session.add_all([mobiles, laptops, men, women])
        
        # Brands
        apple = Brand(name='Apple')
        samsung = Brand(name='Samsung')
        nike = Brand(name='Nike')
        adidas = Brand(name='Adidas')
        
        db.session.add_all([apple, samsung, nike, adidas])
        db.session.commit()
        
        print("Data seeded successfully!")

if __name__ == '__main__':
    seed_data()
