# Hotel Management System

A full-featured hotel booking and management web application built with Django. Supports customer self-service (register, book, cancel, view invoice) and staff operations (room management, check-in/out, reports).

## Features

- Customer registration and login (phone as username)
- **📧 Email notifications** (registration, booking, check-in, check-out, cancellation)
- International phone support
- Precise datetime booking with calendar visualization
- Multiple non-conflicting bookings on the same room
- Same-day check-in/out allowed (minimum 1 hour)
- Actual billing based on real stay duration
- Staff room management (CRUD)
- Reports with total revenue
- PDF invoices (ReportLab)
- Strict status rules (superuser override)
- Responsive Bootstrap 5 UI

## Quick Start

### Prerequisites
- Python

### Installation

1. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate    # Linux/Mac
venv\\Scripts\\activate       # Windows
```

2. Install dependencies
```bash
pip install django reportlab python-dotenv
```

3. Configure environment (optional)
```bash
# Email configuration is in .env file (already created)
# Default: Console mode (emails print to terminal)
# For Gmail: Edit .env and add your Gmail App Password
```

4. Run migrations and create database
```bash
python manage.py makemigrations
python manage.py migrate
```

5. (Optional) Create superuser account
```bash
python manage.py createsuperuser
```

6. Start development server
```bash
python manage.py runserver
```

Visit http://127.0.0.1:8000

**That's it! No need to set environment variables manually.**

---

## 🚀 Quick Run (After First Setup)

Once you've completed the installation steps above, just run:

```bash
# Activate virtual environment (if not already activated)
venv\Scripts\activate     # Windows
source venv/bin/activate  # Linux/Mac

# Start server - configuration loaded automatically from .env
python manage.py runserver
```

All settings (including email) are automatically loaded from `.env` file!

---

## Default Accounts

### Superuser (full control, including status override)
Create via `python manage.py createsuperuser` or use this pre-made:

- Username: admin
- Password: ManUtd123

### Staff (room management, check-in/out, reports)
Create via admin panel of superuser accounts or use this pre-made:
- Username: staff
- Password: ManUtd123

### Customer accounts (can register/book/cancel)
Create via /register/ or use these pre-made:
- Username: +123456789
- Password: ManUtd123

- Username: +987654321
- Password: ManUtd123

## Usage

- Guests: Browse rooms, register/login to book
- Customers: Book slots, cancel own bookings, view invoices
- Staff: Manage rooms, check-in/out guests, view reports
- Superuser: All staff powers + force any room status change (for debugging)

## Notes

- Timezone: Asia/Ho\_Chi\_Minh (GMT+7)
- Currency: VND (configurable in models)
- PDF invoices generated with ReportLab (no native deps)
- Calendar shows occupied periods in red (all views)

## Email Configuration

### Quick Setup (Recommended)

**No manual environment variables needed!** Just edit the `.env` file:

1. **Open `.env` file** in the project root
2. **For development** (default): Already configured! Emails print to console
3. **For production** (Gmail): Uncomment and fill in these lines:
   ```
   EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
   EMAIL_HOST_USER=your_email@gmail.com
   EMAIL_HOST_PASSWORD=your_app_password_here
   DEFAULT_FROM_EMAIL=6Sea Hotel <your_email@gmail.com>
   ```

### Development Mode (Default)
By default, emails are printed to the console where you run `python manage.py runserver`. **No configuration needed!**

### Production Mode (Real Email Sending)

**⚠️ IMPORTANT:** You **CANNOT** use your regular Gmail password for SMTP. You **MUST** use Gmail App Password!

1. **Create Gmail App Password:**
   - Step 1: Go to https://myaccount.google.com/security
   - Step 2: Enable **2-Step Verification** (required!)
   - Step 3: Go to https://myaccount.google.com/apppasswords
   - Step 4: Select app: "Mail", device: "Windows Computer"
   - Step 5: Click "Generate" → Copy the **16-character password** (format: `xxxx xxxx xxxx xxxx`)
   - ⚠️ **This is NOT your regular Gmail password!**

2. **Edit `.env` file:**
   - Open `.env` in project root
   - Uncomment the Gmail section
   - Replace `your_email@gmail.com` with your Gmail
   - Replace `your_app_password_here` with App Password from Step 5
   - Save the file

3. **Restart server:**
   ```bash
   python manage.py runserver
   ```
   **That's it!** No need to set environment variables in terminal anymore.

4. **Test Email Configuration:**
   ```bash
   python manage.py test_email your_email@gmail.com
   ```
   
   **Expected output:**
   - ✓ Success: "Test email sent successfully!"
   - ✗ Error 535 "Username and Password not accepted": You're using regular password instead of App Password!

### Email Notifications Sent:
- ✉️ **Welcome Email** - After successful registration
- 📅 **Booking Confirmation** - When a room is booked
- ❌ **Cancellation Notice** - When booking is cancelled
- 🔑 **Check-in Confirmation** - When guest checks in
- 💰 **Check-out Receipt** - When guest checks out (with invoice link)

**Note:** Emails are only sent if the customer has an email address in their profile.

