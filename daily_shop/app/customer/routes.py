from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from . import customer
from ..models import Product, Category, Cart, CartItem, Wishlist, db

@customer.route('/')
def index():
    from ..models import Banner
    banners = Banner.query.filter_by(is_active=True).order_by(Banner.order).all()
    products = Product.query.filter_by(is_active=True).limit(8).all()
    return render_template('customer/index.html', products=products, banners=banners)

@customer.route('/products')
def products():
    page = request.args.get('page', 1, type=int)
    products = Product.query.filter_by(is_active=True).paginate(page=page, per_page=12)
    return render_template('customer/products.html', products=products)

@customer.route('/product/<int:id>')
def product_detail(id):
    product = Product.query.get_or_404(id)
    return render_template('customer/product_detail.html', product=product)

@customer.route('/cart/add/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    product = Product.query.get_or_404(product_id)
    quantity = int(request.form.get('quantity', 1))
    
    # Check if user has a cart
    cart = Cart.query.filter_by(user_id=current_user.id).first()
    if not cart:
        cart = Cart(user_id=current_user.id)
        db.session.add(cart)
        db.session.commit()
    
    # Check if item already in cart
    cart_item = CartItem.query.filter_by(cart_id=cart.id, product_id=product_id).first()
    if cart_item:
        cart_item.quantity += quantity
    else:
        cart_item = CartItem(cart_id=cart.id, product_id=product_id, quantity=quantity)
        db.session.add(cart_item)
    
    db.session.commit()
    flash('Item added to cart!')
    return redirect(url_for('customer.view_cart'))

@customer.route('/cart')
@login_required
def view_cart():
    cart = Cart.query.filter_by(user_id=current_user.id).first()
    if not cart:
        return render_template('customer/cart.html', items=[], total=0)
    
    total = sum(item.product.price * item.quantity for item in cart.items)
    return render_template('customer/cart.html', items=cart.items, total=total)

@customer.route('/cart/remove/<int:item_id>')
@login_required
def remove_from_cart(item_id):
    cart_item = CartItem.query.get_or_404(item_id)
    if cart_item.cart.user_id != current_user.id:
        return redirect(url_for('customer.index'))
        
    db.session.delete(cart_item)
    db.session.commit()
    flash('Item removed from cart.')
    return redirect(url_for('customer.view_cart'))

@customer.route('/wishlist/add/<int:product_id>')
@login_required
def add_to_wishlist(product_id):
    product = Product.query.get_or_404(product_id)
    wishlist_item = Wishlist.query.filter_by(user_id=current_user.id, product_id=product_id).first()
    
    if not wishlist_item:
        wishlist_item = Wishlist(user_id=current_user.id, product_id=product_id)
        db.session.add(wishlist_item)
        db.session.commit()
        flash('Product added to wishlist!')
    else:
        flash('Product already in wishlist.')
    
    return redirect(url_for('customer.view_wishlist'))

@customer.route('/wishlist')
@login_required
def view_wishlist():
    items = Wishlist.query.filter_by(user_id=current_user.id).all()
    # Fetch products for these items
    products = [Product.query.get(item.product_id) for item in items]
    return render_template('customer/wishlist.html', products=products)

@customer.route('/wishlist/remove/<int:product_id>')
@login_required
def remove_from_wishlist(product_id):
    wishlist_item = Wishlist.query.filter_by(user_id=current_user.id, product_id=product_id).first_or_404()
    db.session.delete(wishlist_item)
    db.session.commit()
    flash('Product removed from wishlist.')
    return redirect(url_for('customer.view_wishlist'))

from ..models import Order, OrderItem

@customer.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart = Cart.query.filter_by(user_id=current_user.id).first()
    if not cart or not cart.items:
        flash('Your cart is empty.')
        return redirect(url_for('customer.products'))
    
    total = sum(item.product.price * item.quantity for item in cart.items)
    
    # Fetch saved addresses
    from ..models import Address
    saved_addresses = Address.query.filter_by(user_id=current_user.id).order_by(Address.is_default.desc(), Address.created_at.desc()).all()
    
    if request.method == 'POST':
        payment_method = request.form.get('payment_method', 'cod')
        
        # Build full address from form fields
        full_name = request.form.get('full_name')
        phone = request.form.get('phone')
        address_line1 = request.form.get('address_line1')
        address_line2 = request.form.get('address_line2', '')
        city = request.form.get('city')
        state = request.form.get('state')
        pincode = request.form.get('pincode')
        
        shipping_address = f"{full_name}\n{phone}\n{address_line1}"
        if address_line2:
            shipping_address += f"\n{address_line2}"
        shipping_address += f"\n{city}, {state} - {pincode}"
        
        # Save address if requested
        if request.form.get('save_address'):
            from ..models import Address
            new_address = Address(
                user_id=current_user.id,
                full_name=full_name,
                phone=phone,
                address_line1=address_line1,
                address_line2=address_line2,
                city=city,
                state=state,
                pincode=pincode,
                is_default=False
            )
            db.session.add(new_address)
        
        # Create Order with 'pending' status for UPI, 'placed' for COD
        order = Order(
            user_id=current_user.id,
            total_amount=total,
            shipping_address=shipping_address,
            status='pending' if payment_method == 'upi' else 'placed'
        )
        db.session.add(order)
        db.session.commit()
        
        # Move items to OrderItem
        for item in cart.items:
            order_item = OrderItem(
                order_id=order.id,
                product_id=item.product_id,
                quantity=item.quantity,
                price=item.product.price
            )
            db.session.add(order_item)
            # Reduce stock
            item.product.stock -= item.quantity
        
        # Clear Cart
        for item in cart.items:
            db.session.delete(item)
        
        db.session.commit()
        
        # Redirect based on payment method
        if payment_method == 'upi':
            return redirect(url_for('customer.upi_payment', order_id=order.id))
        else:
            flash('Order placed successfully with Cash on Delivery!')
            return redirect(url_for('customer.orders'))
        
    return render_template('customer/checkout.html', cart=cart, total=total, saved_addresses=saved_addresses)

@customer.route('/payment/upi/<int:order_id>')
@login_required
def upi_payment(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != current_user.id:
        return redirect(url_for('customer.orders'))
    
    # Generate UPI Link (Mock VPA)
    # Format: upi://pay?pa=<vpa>&pn=<name>&am=<amount>&tr=<transaction_id>&tn=<note>
    vpa = "dailyshop@upi"
    name = "Daily Shop"
    amount = f"{order.total_amount:.2f}"
    transaction_ref = f"ORDER{order.id}"
    note = f"Payment for Order #{order.id}"
    
    upi_link = f"upi://pay?pa={vpa}&pn={name}&am={amount}&tr={transaction_ref}&tn={note}"
    
    return render_template('customer/upi_payment.html', order=order, upi_link=upi_link)

@customer.route('/payment/success/<int:order_id>')
@login_required
def payment_success(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != current_user.id:
        return redirect(url_for('customer.orders'))
    
    # Mark order as placed
    order.status = 'placed'
    db.session.commit()
    
    flash('Payment successful! Your order has been placed.')
    return redirect(url_for('customer.orders'))

@customer.route('/payment/cancel/<int:order_id>')
@login_required
def cancel_payment(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != current_user.id:
        return redirect(url_for('customer.orders'))
    
    # Mark order as cancelled and restore stock
    order.status = 'cancelled'
    
    for item in order.items:
        item.product.stock += item.quantity
    
    db.session.commit()
    
    flash('Order cancelled successfully. Stock has been restored.', 'info')
    return redirect(url_for('customer.orders'))

@customer.route('/orders')
@login_required
def orders():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template('customer/orders.html', orders=orders)

@customer.route('/orders/<int:order_id>')
@login_required
def order_detail(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != current_user.id:
        return redirect(url_for('customer.orders'))
    return render_template('customer/order_detail.html', order=order)

@customer.route('/addresses')
@login_required
def addresses():
    from ..models import Address
    addresses = Address.query.filter_by(user_id=current_user.id).order_by(Address.is_default.desc(), Address.created_at.desc()).all()
    return render_template('customer/addresses.html', addresses=addresses)

@customer.route('/addresses/add', methods=['GET', 'POST'])
@login_required
def add_address():
    if request.method == 'POST':
        from ..models import Address
        
        new_address = Address(
            user_id=current_user.id,
            full_name=request.form.get('full_name'),
            phone=request.form.get('phone'),
            address_line1=request.form.get('address_line1'),
            address_line2=request.form.get('address_line2'),
            city=request.form.get('city'),
            state=request.form.get('state'),
            pincode=request.form.get('pincode'),
            is_default=bool(request.form.get('is_default'))
        )
        
        # If this is set as default, unset all other defaults
        if new_address.is_default:
            Address.query.filter_by(user_id=current_user.id, is_default=True).update({'is_default': False})
        
        db.session.add(new_address)
        db.session.commit()
        flash('Address added successfully!', 'success')
        return redirect(url_for('customer.addresses'))
    
    return render_template('customer/add_address.html')

@customer.route('/addresses/delete/<int:address_id>', methods=['POST'])
@login_required
def delete_address(address_id):
    from ..models import Address
    address = Address.query.get_or_404(address_id)
    
    if address.user_id != current_user.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('customer.addresses'))
    
    db.session.delete(address)
    db.session.commit()
    flash('Address deleted successfully!', 'success')
    return redirect(url_for('customer.addresses'))
