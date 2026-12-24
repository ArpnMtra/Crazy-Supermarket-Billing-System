# 🛒 Crazy Supermarket Billing System.............

A full-stack **Supermarket Billing Management System** developed using **Python, Flask, MySQL, and Razorpay**. The application simplifies supermarket billing operations by providing customer management, product search, real-time inventory tracking, automated bill generation, and secure online payment verification.

Designed with a responsive user interface and a transactional backend, the system ensures accurate billing, reliable stock management, and a smooth checkout experience.

---

## ✨ Features

### 👥 Customer Management
- Search existing customers using their phone numbers.
- Register new customers directly from the billing interface.
- Maintain customer information in a MySQL database.

### 📦 Product Management & Inventory
- Search products by Product ID, Name, or Category.
- Display product prices and available stock in real time.
- Validate product availability before adding items to a bill.
- Automatically update inventory after successful billing.

### 🧾 Smart Billing System
- Generate bills with automatic total calculation.
- Maintain detailed invoice summaries and itemized bill records.
- Use MySQL transactions to ensure data consistency.
- Implement row-level locking using `SELECT ... FOR UPDATE` to prevent overselling during simultaneous transactions.
- Automatically roll back database changes if a transaction fails.

### 💳 Online Payment Integration
- Integrated with **Razorpay Payment Gateway**.
- Create payment orders securely from the Flask backend.
- Verify payment signatures using cryptographic verification.
- Configured in Razorpay Test Mode for safe payment testing.

### 🖥️ Receipt Generation
- Responsive and user-friendly billing interface.
- QR code scanning support for product identification.
- Generate downloadable PDF bills and receipts.
- Promotional header banner and supermarket branding.

---

## 🛠️ Technology Stack

|        Component       |       Technologies      |
|------------------------|-------------------------|
| Frontend               | HTML5, CSS3, JavaScript |
| Backend                | Python, Flask |
| Database               | MySQL 8.x |
| Database Connectivity  | MySQL Connector |
| Payment Gateway        | Razorpay API |
| WSGI Server            | Gunicorn |
| Deployment             | Render |
| Database Hosting       | Clever Cloud |

---

## 🏗️ System Architecture (IMP For understanding the Workflow)

The application follows a client-server architecture in which the browser communicates with the Flask backend through REST APIs. The backend handles business logic, database operations, and payment processing.

```
              ┌──────────────────────────────┐
              │       CLIENT (BROWSER)       │
              │                              │
              │  HTML5 / CSS3 / JavaScript   │
              │  QR Code Scanner             │
              │  Razorpay Checkout Widget    │
              └──────────────┬───────────────┘
                             │
                       HTTPS / REST API
                             │
                             ▼
              ┌──────────────────────────────┐
              │       FLASK BACKEND          │
              │                              │
              │  Python + Flask (app.py)     │
              │  Gunicorn WSGI Server        │
              │                              │
              │  • Customer Management       │
              │  • Product Search            │
              │  • Inventory Management      │
              │  • Billing & Transactions    │
              │  • Payment Verification      │
              └──────────┬───────────┬───────┘
                         │           │
                 MySQL Protocol      │ HTTPS
                         │           │
                         ▼           ▼
              ┌────────────────┐  ┌────────────────┐
              │  MYSQL DATABASE│  │ RAZORPAY API   │
              │                │  │                │
              │ • Customers    │  │ • Order        │
              │ • Products     │  │   Creation     │
              │ • Bill Summary │  │ • Payment      │
              │ • Bill Details │  │   Verification │
              └────────────────┘  └────────────────┘
```

### Deployment Architecture

- **Application Hosting:** Render Cloud
- **Database Hosting:** Clever Cloud
- **Backend Server:** Gunicorn with Flask
- **Payment Processing:** Razorpay Test Mode
- **Communication:** HTTPS for API communication and secure database connectivity.

---

## 🗄️ Database Design

The application uses a relational MySQL database consisting of four main tables.

|      Table Name        |                                   Description                                                 |
|------------------------|-----------------------------------------------------------------------------------------------|
| `cust_details`         | Stores customer information such as Customer ID, Full Name, Address, and Phone Number.        |
| `product_details_tb`   | Stores product information, including Product ID, Name, Price, Category, and Available Stock. |
| `bill_summary_tb`      | Maintains master invoice records, linking customers with their respective bill amounts.       |
| `bill_details_tb`      | Stores itemized billing information, including Bill ID, Product ID, Price, and Quantity.      |

### Database Relationships

- Each customer can have multiple bills.
- Each bill is associated with a customer through `cust_id`.
- Each bill can contain multiple products.
- The bill details table maintains individual product entries for every bill.
- Product stock is updated according to the quantity purchased.

---

## 📁 Project Structure

```text
Crazy-Supermarket-Billing-System/
│
├── app.py                         # Main Flask application
│                                  # REST APIs, database operations
│                                  # and Razorpay integration
│
├── requirements.txt               # Python dependencies
│
├── .gitignore                     # Files excluded from Git
│
├── .env                           # Environment variables
│                                  # (Not committed to GitHub)
│
├── templates/
│   └── index.html                 # Main POS billing interface
│
└── static/
    └── crazy-supermarket-logo.png # Supermarket logo and branding
```

---

## ⚙️ Installation & Setup

Follow these steps to run the project locally.

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/Crazy-Supermarket-Billing-System.git
```

### 2. Navigate to the Project Directory

```bash
cd Crazy-Supermarket-Billing-System
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the root directory and add your database and Razorpay credentials.

```env
DB_HOST=your_database_host
DB_USER=your_database_username
DB_PASSWORD=your_database_password
DB_NAME=your_database_name

RAZORPAY_KEY_ID=your_razorpay_key_id
RAZORPAY_KEY_SECRET=your_razorpay_key_secret
```

Replace the placeholder values with your actual credentials.

### 6. Run the Application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000/
```

---

## 🔐 Security & Important Notes

1. **Environment Variables:** Database credentials and Razorpay API keys are stored in environment variables instead of being hardcoded into the source code.
2. **Git Security:** The `.env` file is excluded from version control using `.gitignore`.
3. **Database Transactions:** MySQL transactions ensure that billing and inventory updates remain consistent.
4. **Payment Verification:** Razorpay payment signatures are verified on the server side to validate payment authenticity.
5. **Test Mode:** Razorpay is configured in Test Mode. No real money is charged during payment testing (Try to use Net banking option or any dummy Card details).

---

## 👨‍💻 Project Information

**Project Name:** Crazy Supermarket Billing System

**Project Type:** Full-Stack Web Application

**Backend:** Python (Flask)

**Database:** MySQL

**Payment Gateway:** Razorpay

**Deployment:** Render & Clever Cloud

---

⭐ If you find this project useful, consider giving the repository a star!

