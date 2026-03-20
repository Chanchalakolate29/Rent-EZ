from flask import Flask, render_template, request, redirect, url_for, session
import re
from flask_mail import Mail, Message
import sqlite3
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
import os
import functools

def get_db_connection():
    conn = sqlite3.connect('rental_system.db')
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn

def login_required(f):
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


app = Flask(__name__)
app.secret_key = 'your_secret_key'

# Flask mail configuration  
app.config['MAIL_SERVER']='smtp.gmail.com'  
app.config['MAIL_PORT']= 465  
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME', 'chanchalakolate29@gmail.com')  
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD', 'dcefdjkuagjtvkhm') # Using fallback for development only
app.config['MAIL_USE_TLS'] = False  
app.config['MAIL_USE_SSL'] = True

# Instantiate the Mail class  
mail = Mail(app) 

conn = sqlite3.connect('rental_system.db')
cur = conn.cursor()


cur.execute('''CREATE TABLE IF NOT EXISTS users_registration
               (id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                password TEXT NOT NULL,
                contact INTEGER)''')


# Create the table with customer details
cur.execute('''CREATE TABLE IF NOT EXISTS customer_details
               (Cust_id INTEGER PRIMARY KEY,
                regi_date DATE,
                cust_name TEXT NOT NULL,
                email TEXT NOT NULL,
                contact INTEGER,
                location TEXT NOT NULL,
                cardnumber INTEGER,
                expiration TEXT NOT NULL,
                cvv INTEGER)''')

cur.execute('''CREATE TABLE IF NOT EXISTS Product_detail
               (Prod_id INTEGER PRIMARY KEY AUTOINCREMENT,
                Cust_id INTEGER,
                regi_date DATE,
                product_name TEXT NOT NULL,
                Rental_period INT NOT NULL,
                cost_per_day FLOAT,
                total_amount FLOAT,
                Pickup_Delivery_Option TEXT NOT NULL)''')

# Manually set the initial value for the autoincrement column
cur.execute('''INSERT INTO SQLITE_SEQUENCE (name, seq) 
               VALUES ("Product_detail", 1000)''')


# Create the product_details table if it doesn't exist
cur.execute('''CREATE TABLE IF NOT EXISTS Stock_details
               (id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                price REAL NOT NULL,
                quantity_remaining INTEGER NOT NULL,
                quantity_rented INTEGER,
                UNIQUE(product_name, price))''')
                

cur.execute('''CREATE TABLE IF NOT EXISTS Delivery_address
               (id INTEGER PRIMARY KEY AUTOINCREMENT,
                Cust_id INTEGER,
                Pickup_Delivery_Option TEXT ,
                street_address_1 TEXT,
                street_address_2 TEXT ,
                city TEXT ,
                zip_code INTEGER,
                FOREIGN KEY (Cust_id) REFERENCES customer_details(Cust_id))''')

cur.execute('''CREATE TABLE IF NOT EXISTS Pickup_point
               (id INTEGER PRIMARY KEY AUTOINCREMENT,
                Cust_id INTEGER,
                Pickup_Delivery_Option TEXT,
                Selected_Pickup_point TEXT,
                FOREIGN KEY (Cust_id) REFERENCES customer_details(Cust_id))''')

conn.commit()
conn.close()

# Establish a connection to the SQLite database
conn = sqlite3.connect('rental_system.db')
cur = conn.cursor()

# List of product details, each item in the list is a tuple containing product_name, price, quantity_rented, and quantity_remaining
product_detail = [
    ('Seeder', 200, 0, 10),
    ('Tractor', 1500, 0, 10),
    ('Land Leveler', 500, 0, 10),
    ('Hand Sprayer', 100, 0, 10),
    ('Sprayer (Petrol)', 200, 0, 10),
    ('Winnower', 200, 0, 10)
    ]

# SQL statement to insert product details
sql_insert = 'INSERT OR IGNORE INTO Stock_details (product_name, price, quantity_rented, quantity_remaining) VALUES (?, ?, ?, ?)'

try:
    cur.executemany(sql_insert, product_detail)
    conn.commit()
except sqlite3.Error as e:
    print("Database Initialization Error:", e)
finally:
    conn.close()

@app.route('/home')
@login_required
def home():
    return render_template('home.html', name=session['user_name'])


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        print("Heyy")
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        contact = request.form['contact']
        conn = sqlite3.connect('rental_system.db')
        cur = conn.cursor()
        cur.execute('SELECT * FROM users_registration WHERE name = ? ', (name,))
        a=cur.fetchone()
        if a:
            print("chanchala....")
            error = 'Username already exists !'
            return render_template('register.html', error=error)
        # Validate username
        if not re.match("^[a-zA-Z0-9_]*$", name):
            error = 'Invalid username. Only letters, numbers and underscore allowed.'
            return render_template('register.html', error=error)
        # Validate email
        if not re.match(r'^[\w-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$', email):
            error = 'Invalid email address.'
            return render_template('register.html', error=error)
        # Validate password
        if not re.match(r'^(?=.*\d)(?=.*[a-z])(?=.*[a-zA-Z0-9]).{8,}$', password):
            return render_template('register.html', error='Invalid password! Must contain at least one lowercase letter, one digit, and be at least 8 characters long.')
        
        hashed_password = generate_password_hash(password)
        
        conn = sqlite3.connect('rental_system.db')
        cur = conn.cursor()
        cur.execute('INSERT INTO users_registration (name, email, password, contact) VALUES (?, ?, ?, ?)', (name, email, hashed_password, contact))
        conn.commit()
        conn.close()
        return redirect(url_for('login'))
    else:
        return render_template('register.html')

@app.route('/')
@app.route('/login', methods=['GET', 'POST'])
def login():
    print("Hello")
    if request.method == 'POST':
        print("Hii")
        name = request.form['name']
        if name.lower() == 'admin':
            return render_template('register.html', error="Error: The username 'admin' is reserved.")
            
        password = request.form['password']
        conn = sqlite3.connect('rental_system.db')
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute('SELECT * FROM users_registration WHERE name = ?', (name,))
        user = cur.fetchone()
        conn.close()
        
        # Verify user exists and password matches
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            return redirect(url_for('home'))
        else:
            return render_template('login.html', error='Invalid name or password.')
    else:
        print("BYE")
        return render_template('login.html')

@app.route('/product')
@login_required
def product():
    return render_template('product.html')

@app.route('/prod1')
@login_required
def prod1():
    return render_template('prod1.html')

@app.route('/prod2')
@login_required
def prod2():
    return render_template('prod2.html')

@app.route('/prod3')
@login_required
def prod3():
    return render_template('prod3.html')

@app.route('/prod4')
@login_required
def prod4():
    return render_template('prod4.html')

@app.route('/prod5')
@login_required
def prod5():
    return render_template('prod5.html')

@app.route('/prod6')
@login_required
def prod6():
    return render_template('prod6.html')

@app.route('/Termscondition')
def terms_condition():
    return render_template('Termscondition.html')

@app.route('/return_to_payment', methods=['POST'])
@login_required
def return_to_payment():
    # Process any necessary data here if needed
    return redirect(url_for('payment'))


@app.route('/payment', methods=['GET', 'POST'])
@login_required
def payment():
    if request.method == 'POST':
        from datetime import datetime
        import re

        product_price_map = {
            "Seeder": 200,
            "Tractor": 1500,
            "Land Leveler": 500,
            "Hand Sprayer": 100,
            "Sprayer (Petrol)": 200,
            "Winnower": 200
        }

        # Form data
        name = request.form['name']
        email = request.form['email']
        contact = request.form['contact']
        cardnumber = request.form['cardnumber']
        expiration = request.form['expiration']
        cvv = request.form['cvv']
        product_name = request.form['product']
        location = request.form['location']
        Delivery_option = request.form['delivery-option']
        startdate = datetime.strptime(request.form['startdate'], '%Y-%m-%d')
        enddate = datetime.strptime(request.form['enddate'], '%Y-%m-%d')

        # Inventory check
        with get_db_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT quantity_remaining FROM Stock_details WHERE product_name = ?", (product_name,))
            stock = cur.fetchone()
            if stock and stock['quantity_remaining'] <= 0:
                return render_template('payment.html', error=f"Sorry, {product_name} is currently out of stock.")

        # Date diff and cost
        if enddate < startdate:
            return render_template('payment.html', error="Error: The end date cannot be earlier than the start date.")
            
        count_day = max((enddate - startdate).days, 0)
        cost_per_day = product_price_map[product_name]
        total = cost_per_day * count_day

        if Delivery_option == 'Delivery':
            shipping = 275 if product_name == 'Tractor' else 75
            total += shipping
        else:
            shipping = 0  # No shipping

        # Validations
        if not re.match("^[a-zA-Z]*$", name):
            return render_template('payment.html', error='Invalid username. Only letters allowed.')
        if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email):
            return render_template('payment.html', error='Invalid email address.')

        current_date = datetime.now().date()

        # Check or insert customer
        with get_db_connection() as conn:
            cur = conn.cursor()

            cur.execute("""SELECT Cust_id FROM customer_details WHERE 
                           cust_name = ? AND email = ? AND contact = ? AND location = ?""",
                        (name, email, contact, location))
            row = cur.fetchone()

            if row:
                cust_id = row[0]
            else:
                cur.execute("SELECT MAX(Cust_id) FROM customer_details")
                max_id = cur.fetchone()[0]
                cust_id = (max_id or 5000) + 1

                cur.execute("""INSERT INTO customer_details 
                               (Cust_id, regi_date, cust_name, email, contact, location, cardnumber, expiration, cvv)
                               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                            (cust_id, current_date, name, email, contact, location, cardnumber, expiration, cvv))

            # Product details insert
            cur.execute("""INSERT INTO Product_detail 
                           (Cust_id, regi_date, product_name, Rental_period, cost_per_day, total_amount, Pickup_Delivery_Option)
                           VALUES (?, ?, ?, ?, ?, ?, ?)""",
                        (cust_id, current_date, product_name, count_day, cost_per_day, total, Delivery_option))

        # Update stock
        with get_db_connection() as conn:
            cur = conn.cursor()
            cur.execute("""UPDATE Stock_details SET 
                            quantity_rented = quantity_rented + 1, 
                            quantity_remaining = quantity_remaining - 1 
                            WHERE product_name = ?""",
                        (product_name,))
            conn.commit()

        # Delivery or pickup address
        if Delivery_option == 'Delivery':
            street1 = request.form.get('street-address-1')
            street2 = request.form.get('street-address-2')
            city = request.form.get('city')
            zip_code = request.form.get('zip-code')
            full_address = ", ".join(filter(None, [street1, street2, city, zip_code]))

            with get_db_connection() as conn:
                cur = conn.cursor()
                cur.execute("""INSERT INTO Delivery_address 
                               (Cust_id, Pickup_Delivery_Option, street_address_1, street_address_2, city, zip_code) 
                               VALUES (?, ?, ?, ?, ?, ?)""",
                            (cust_id, Delivery_option, street1, street2, city, zip_code))
                conn.commit()
            delivery_info = full_address
        else:
            pickup_point = request.form.get('pickup-addresses')
            with get_db_connection() as conn:
                cur = conn.cursor()
                cur.execute("""INSERT INTO Pickup_point 
                               (Cust_id, Pickup_Delivery_Option, Selected_Pickup_point) 
                               VALUES (?, ?, ?)""",
                            (cust_id, Delivery_option, pickup_point))
                conn.commit()
            delivery_info = pickup_point

        # Send mail
        msg = Message('Rent-EZ Payment Confirmation', sender='chanchalakolate29@gmail.com', recipients=[email])
        if Delivery_option == 'Delivery':
            msg.body = f'''Dear {name},

Thank you for your payment. Your order has been confirmed.

Product: {product_name}
Rental Days: {count_day}
Total Cost (with shipping): ₹{total}
Delivery Address: {delivery_info}

Regards,
Rent-EZ Team'''
        else:
            msg.body = f'''Dear {name},

Thank you for your payment. Your order has been confirmed.

Product: {product_name}
Rental Days: {count_day}
Total Cost: ₹{total}
Pickup Point: {delivery_info}

Regards,
Rent-EZ Team'''

        try:
            mail.send(msg)
        except Exception as e:
            print(f"Warning: Failed to send confirmation email. Error: {e}")
        
        session['total'] = total
        return redirect(url_for('confirmation'))
    else:
        return render_template('payment.html')

@app.route('/confirmation')
@login_required
def confirmation():
    total = session.get('total', 0)
    return render_template('confirmation.html', total=total)

@app.route('/my-rentals')
@login_required
def my_rentals():
    cust_name = session['user_name']
    with get_db_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT pd.*, cd.location, cd.regi_date as order_date
            FROM Product_detail pd
            JOIN customer_details cd ON pd.Cust_id = cd.Cust_id
            WHERE cd.cust_name = ?
            ORDER BY cd.regi_date DESC
        """, (cust_name,))
        rentals = cur.fetchall()
    return render_template('my_rentals.html', rentals=rentals)

@app.route('/admin')
@login_required
def admin():
    if session.get('user_name') != 'admin':
        return "Access Denied: Admin privileges required.", 403
        
    with get_db_connection() as conn:
        cur = conn.cursor()
        # Fetch all rental records
        cur.execute("""
            SELECT pd.*, cd.cust_name, cd.email as cust_email, cd.contact, cd.location, cd.regi_date as order_date
            FROM Product_detail pd
            JOIN customer_details cd ON pd.Cust_id = cd.Cust_id
            ORDER BY cd.regi_date DESC
        """)
        all_rentals = cur.fetchall()
        
        # Fetch all stock levels
        cur.execute("SELECT * FROM Stock_details")
        stock_levels = cur.fetchall()
        
    return render_template('admin.html', rentals=all_rentals, stock=stock_levels)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)






