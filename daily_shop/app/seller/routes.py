from flask import render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from . import seller
from .forms import ProductForm
from ..models import Product, Category, Brand, db
from ..extensions import db

@seller.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'seller':
        return redirect(url_for('customer.index'))
    
    # Calculate stats
    products = Product.query.filter_by(seller_id=current_user.id).all()
    product_count = len(products)
    
    # Get orders containing seller's products
    # This is a simplified approach. Ideally, we'd query OrderItems directly.
    from ..models import OrderItem, Order
    
    seller_order_items = db.session.query(OrderItem).join(Product).filter(Product.seller_id == current_user.id).all()
    
    total_sales = sum(item.price * item.quantity for item in seller_order_items)
    
    # Count unique orders
    order_ids = set(item.order_id for item in seller_order_items)
    orders_pending = Order.query.filter(Order.id.in_(order_ids), Order.status == 'placed').count()
    
    return render_template('seller/dashboard.html', 
                         product_count=product_count, 
                         total_sales=total_sales, 
                         orders_pending=orders_pending)

@seller.route('/products/add', methods=['GET', 'POST'])
@login_required
def add_product():
    if current_user.role != 'seller':
        return redirect(url_for('customer.index'))
    
    form = ProductForm()
    # Populate categories and brands
    form.category.choices = [(c.id, c.name) for c in Category.query.all()]
    form.brand.choices = [(b.id, b.name) for b in Brand.query.all()]
    
    if form.validate_on_submit():
        product = Product(
            name=form.name.data,
            description=form.description.data,
            price=form.price.data,
            stock=form.stock.data,
            category_id=form.category.data,
            brand_id=form.brand.data,
            image_url=form.image_url.data,
            seller_id=current_user.id
        )
        db.session.add(product)
        db.session.commit()
        flash('Product added successfully!')
        return redirect(url_for('seller.dashboard'))
        
    return render_template('seller/add_product.html', form=form)

@seller.route('/products')
@login_required
def my_products():
    if current_user.role != 'seller':
        return redirect(url_for('customer.index'))
    products = Product.query.filter_by(seller_id=current_user.id).all()
    return render_template('seller/my_products.html', products=products)

@seller.route('/products/edit/<int:product_id>', methods=['GET', 'POST'])
@login_required
def edit_product(product_id):
    if current_user.role != 'seller':
        return redirect(url_for('customer.index'))
    
    product = Product.query.get_or_404(product_id)
    if product.seller_id != current_user.id:
        flash('You do not have permission to edit this product.', 'danger')
        return redirect(url_for('seller.my_products'))
    
    form = ProductForm(obj=product)
    form.category.choices = [(c.id, c.name) for c in Category.query.all()]
    form.brand.choices = [(b.id, b.name) for b in Brand.query.all()]
    
    if form.validate_on_submit():
        product.name = form.name.data
        product.description = form.description.data
        product.price = form.price.data
        product.stock = form.stock.data
        product.category_id = form.category.data
        product.brand_id = form.brand.data
        product.image_url = form.image_url.data
        
        db.session.commit()
        flash('Product updated successfully!', 'success')
        return redirect(url_for('seller.my_products'))
        
    return render_template('seller/edit_product.html', form=form, product=product)

@seller.route('/products/delete/<int:product_id>', methods=['POST'])
@login_required
def delete_product(product_id):
    if current_user.role != 'seller':
        return redirect(url_for('customer.index'))
    
    product = Product.query.get_or_404(product_id)
    if product.seller_id != current_user.id:
        flash('You do not have permission to delete this product.', 'danger')
        return redirect(url_for('seller.my_products'))
    
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted successfully!', 'success')
    return redirect(url_for('seller.my_products'))

@seller.route('/orders')
@login_required
def my_orders():
    if current_user.role != 'seller':
        return redirect(url_for('customer.index'))
    
    # Get orders containing seller's products
    from ..models import OrderItem, Order
    
    # This query fetches orders that contain at least one product from the current seller
    seller_orders = db.session.query(Order).join(OrderItem).join(Product).filter(
        Product.seller_id == current_user.id
    ).distinct().order_by(Order.created_at.desc()).all()
    
    return render_template('seller/my_orders.html', orders=seller_orders)

@seller.route('/orders/<int:order_id>')
@login_required
def order_detail(order_id):
    if current_user.role != 'seller':
        return redirect(url_for('customer.index'))
    
    from ..models import Order
    order = Order.query.get_or_404(order_id)
    
    # Check if this order contains any of the seller's products
    has_seller_product = any(item.product.seller_id == current_user.id for item in order.items)
    
    if not has_seller_product:
        flash('You do not have access to this order.', 'danger')
        return redirect(url_for('seller.my_orders'))
    
    return render_template('seller/order_detail.html', order=order)
