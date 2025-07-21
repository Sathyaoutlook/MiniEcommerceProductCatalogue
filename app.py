from flask import Flask, render_template, request, redirect, url_for, flash, session

app = Flask(__name__)
app.secret_key = 'your_ecommerce_secret_key'  # CHANGE THIS TO A STRONG, RANDOM KEY

# In-memory list to store products. In a real app, this would be a database.
products_data = [
    {
        "id": 1,
        "name": "Laptop Pro X",
        "category": "Electronics",
        "price": 1200.00,
        "description": "High-performance laptop with 16GB RAM and 512GB SSD. Perfect for professionals and gamers.",
        "image": "laptop.jpg"
    },
    {
        "id": 2,
        "name": "Mechanical Keyboard",
        "category": "Electronics",
        "price": 99.99,
        "description": "RGB backlit mechanical keyboard with blue switches for tactile feedback.",
        "image": "keyboard.jpg"
    },
    {
        "id": 3,
        "name": "Wireless Mouse",
        "category": "Electronics",
        "price": 25.50,
        "description": "Ergonomic wireless mouse with adjustable DPI for precision control.",
        "image": "mouse.jpg"
    },
    {
        "id": 4,
        "name": "Noise-Cancelling Headphones",
        "category": "Audio",
        "price": 199.00,
        "description": "Immersive sound experience with active noise cancellation for undisturbed listening.",
        "image": "headphones.jpg"
    },
    {
        "id": 5,
        "name": "4K Ultra HD Monitor",
        "category": "Electronics",
        "price": 450.00,
        "description": "Stunning 27-inch 4K display with vibrant colors and sharp details.",
        "image": "monitor.jpg"
    },
]

@app.before_request
def make_session_permanent():
    # Make session last until browser is closed (default behavior) or set a timedelta
    session.permanent = False

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/products')
def product_list():
    category_filter = request.args.get('category')
    
    if category_filter and category_filter != 'All':
        filtered_products = [p for p in products_data if p['category'].lower() == category_filter.lower()]
    else:
        filtered_products = products_data
        
    categories = sorted(list(set(p['category'] for p in products_data)))
        
    return render_template('product_list.html', 
                           products=filtered_products, 
                           categories=categories,
                           selected_category=category_filter)

@app.route('/product/<int:product_id>', methods=['GET', 'POST'])
def product_detail(product_id):
    product = next((p for p in products_data if p['id'] == product_id), None)
    if not product:
        flash('Product not found!', 'danger')
        return redirect(url_for('product_list'))

    if request.method == 'POST':
        # Add product to cart
        if 'cart' not in session:
            session['cart'] = {}
        
        product_id_str = str(product_id) # Convert to string for dictionary key
        if product_id_str in session['cart']:
            session['cart'][product_id_str]['quantity'] += 1
        else:
            session['cart'][product_id_str] = {
                'id': product['id'],
                'name': product['name'],
                'price': product['price'],
                'image': product['image'],
                'quantity': 1
            }
        flash(f"{product['name']} added to cart!", 'success')
        return redirect(url_for('product_detail', product_id=product_id))

    return render_template('product_detail.html', product=product)

@app.route('/cart')
def view_cart():
    cart_items = []
    total_price = 0
    if 'cart' in session:
        for item_id, item_data in session['cart'].items():
            cart_items.append(item_data)
            total_price += item_data['price'] * item_data['quantity']
            
    return render_template('cart.html', cart_items=cart_items, total_price=total_price)

@app.route('/remove_from_cart/<int:product_id>')
def remove_from_cart(product_id):
    if 'cart' in session:
        product_id_str = str(product_id)
        if product_id_str in session['cart']:
            del session['cart'][product_id_str]
            flash('Item removed from cart!', 'info')
    return redirect(url_for('view_cart'))

@app.route('/clear_cart')
def clear_cart():
    session.pop('cart', None)
    flash('Cart cleared!', 'info')
    return redirect(url_for('view_cart'))

if __name__ == '__main__':
    app.run(debug=True, port=5007)