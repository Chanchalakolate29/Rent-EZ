# Rent-EZ: Agricultural Equipment Rental System

Rent-EZ is a modern, Flask-based web application designed to help farmers easily rent agricultural equipment like Tractors, Seeders, and Sprayers.

## Features
- **Secure Authentication**: Password hashing and protected user routes.
- **Equipment Inventory**: Real-time stock management and availability checks.
- **Rental History**: Users can view their past transactions.
- **Admin Dashboard**: Centralized management of global rentals and stock levels.
- **Email Notifications**: Automated payment confirmation emails (via Flask-Mail).

## Technologies Used
- Python (Flask)
- SQLite3
- HTML5 / CSS3 (Inter & Merriweather typography)
- Bootstrap 4
- Werkzeug (Security)

## How to Run Locally

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd Project_Mini123
   ```

2. **Install dependencies**:
   ```bash
   pip install flask flask-mail werkzeug
   ```

3. **Set Environment Variables**:
   To enable email notifications, set your Gmail credentials:
   ```bash
   set MAIL_USERNAME=your_email@gmail.com
   set MAIL_PASSWORD=your_app_password
   ```

4. **Start the application**:
   ```bash
   python apps.py
   ```
   Open `http://127.0.0.1:5000` in your browser.

## License
MIT License
