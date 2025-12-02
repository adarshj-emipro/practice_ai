# Trigger reload
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from . import admin
from ..models import User, Order, Product, Category, Brand, Coupon, Banner
from ..extensions import db

@admin.before_request
@login_required
def require_admin():
    if current_user.role != 'admin':
        flash('Access denied.', 'danger')
        return redirect(url_for('main.index'))

@admin.route('/dashboard')
def dashboard():
    user_count = User.query.filter(User.role != 'admin').count()
    order_count = Order.query.count()
    product_count = Product.query.count()
    revenue = db.session.query(db.func.sum(Order.total_amount)).scalar() or 0
    
    return render_template('admin/dashboard.html', 
                         user_count=user_count, 
                         order_count=order_count, 
                         product_count=product_count,
                         revenue=revenue)

@admin.route('/users')
def users():
    page = request.args.get('page', 1, type=int)
    users = User.query.filter(User.role != 'admin').paginate(page=page, per_page=20)
    return render_template('admin/users.html', users=users)

@admin.route('/users/<int:user_id>')
def user_detail(user_id):
    user = User.query.get_or_404(user_id)
    return render_template('admin/user_detail.html', user=user)
@admin.route('/products')
def products():
    page = request.args.get('page', 1, type=int)
    products = Product.query.order_by(Product.created_at.desc()).paginate(page=page, per_page=20)
    return render_template('admin/products.html', products=products)

@admin.route('/orders')
def orders():
    page = request.args.get('page', 1, type=int)
    orders = Order.query.order_by(Order.created_at.desc()).paginate(page=page, per_page=20)
    return render_template('admin/orders.html', orders=orders)

@admin.route('/orders/<int:order_id>/update-status', methods=['POST'])
def update_order_status(order_id):
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get('status')
    if new_status:
        order.status = new_status
        db.session.commit()
        flash(f'Order #{order.id} status updated to {new_status}.', 'success')
    return redirect(url_for('admin.orders'))

@admin.route('/coupons')
def coupons():
    coupons = Coupon.query.order_by(Coupon.created_at.desc() if hasattr(Coupon, 'created_at') else Coupon.id.desc()).all()
    return render_template('admin/coupons.html', coupons=coupons)

@admin.route('/banners')
def banners():
    banners = Banner.query.order_by(Banner.order).all()
    return render_template('admin/banners.html', banners=banners)

from .forms import CouponForm, BannerForm

@admin.route('/coupons/add', methods=['GET', 'POST'])
@login_required
def add_coupon():
    if current_user.role != 'admin':
        return redirect(url_for('main.index'))
    
    form = CouponForm()
    if form.validate_on_submit():
        coupon = Coupon(
            code=form.code.data,
            discount_type=form.discount_type.data,
            discount_value=form.discount_value.data,
            valid_from=form.valid_from.data,
            valid_to=form.valid_to.data,
            usage_limit=form.usage_limit.data,
            is_active=form.is_active.data
        )
        db.session.add(coupon)
        db.session.commit()
        flash('Coupon added successfully!', 'success')
        return redirect(url_for('admin.coupons'))
    
    return render_template('admin/add_coupon.html', form=form, title="Add Coupon")

@admin.route('/banners/add', methods=['GET', 'POST'])
@login_required
def add_banner():
    if current_user.role != 'admin':
        return redirect(url_for('main.index'))
    
    form = BannerForm()
    if form.validate_on_submit():
        banner = Banner(
            title=form.title.data,
            image_url=form.image_url.data,
            link_url=form.link_url.data,
            order=form.order.data,
            is_active=form.is_active.data
        )
        db.session.add(banner)
        db.session.commit()
        flash('Banner added successfully!', 'success')
        return redirect(url_for('admin.banners'))
    
    return render_template('admin/add_banner.html', form=form, title="Add Banner")

@admin.route('/banners/edit/<int:banner_id>', methods=['GET', 'POST'])
@login_required
def edit_banner(banner_id):
    if current_user.role != 'admin':
        return redirect(url_for('main.index'))
    
    banner = Banner.query.get_or_404(banner_id)
    form = BannerForm(obj=banner)
    
    if form.validate_on_submit():
        banner.title = form.title.data
        banner.image_url = form.image_url.data
        banner.link_url = form.link_url.data
        banner.order = form.order.data
        banner.is_active = form.is_active.data
        
        db.session.commit()
        flash('Banner updated successfully!', 'success')
        return redirect(url_for('admin.banners'))
    
    return render_template('admin/add_banner.html', form=form, title="Edit Banner", banner=banner)

@admin.route('/banners/delete/<int:banner_id>', methods=['POST'])
@login_required
def delete_banner(banner_id):
    if current_user.role != 'admin':
        return redirect(url_for('main.index'))
    
    banner = Banner.query.get_or_404(banner_id)
    db.session.delete(banner)
    db.session.commit()
    flash('Banner deleted successfully!', 'success')
    return redirect(url_for('admin.banners'))
