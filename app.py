import os
import razorpay
from flask import Flask, render_template, request, jsonify
import mysql.connector
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
RAZORPAY_KEY_ID = os.getenv("RAZORPAY_KEY_ID")
RAZORPAY_KEY_SECRET = os.getenv("RAZORPAY_KEY_SECRET")

razorpay_client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))


def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "My_Shop_Billing"),
    )


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/customers", methods=["GET"])
def get_customer():
    phone = request.args.get("phone", "").strip()
    if not phone:
        return jsonify({"error": "Phone number is required"}), 400

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute("SELECT * FROM cust_details WHERE PH_NUMBER = %s", (phone,))
        customer = cur.fetchone()
        if not customer:
            return jsonify({"found": False}), 404
        return jsonify({"found": True, "customer": customer})
    finally:
        cur.close()
        conn.close()


@app.route("/api/customers", methods=["POST"])
def create_customer():
    data = request.get_json() or {}
    full_name = data.get("full_name", "").strip().upper()
    address = data.get("address", "").strip().upper()
    ph_number = data.get("ph_number", "").strip()

    if not full_name or not ph_number:
        return jsonify({"error": "Full name and phone number are required"}), 400

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(
            "INSERT INTO cust_details (FULL_NAME, ADDRESS, PH_NUMBER) VALUES (%s, %s, %s)",
            (full_name, address, ph_number),
        )
        conn.commit()
        new_id = cur.lastrowid
        cur.execute("SELECT * FROM cust_details WHERE CUST_ID = %s", (new_id,))
        customer = cur.fetchone()
        return jsonify({"customer": customer}), 201
    except mysql.connector.Error as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        cur.close()
        conn.close()


@app.route("/api/products", methods=["GET"])
def list_products():
    q = request.args.get("q", "").strip()
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    try:
        if q:
            like = f"%{q}%"
            cur.execute(
                """
                SELECT p_id, p_name, p_price, p_category, p_stock
                FROM product_details_tb
                WHERE p_id = %s OR p_name LIKE %s OR p_category LIKE %s
                ORDER BY p_id
                """,
                (int(q) if q.isdigit() else -1, like, like),
            )
        else:
            cur.execute(
                "SELECT p_id, p_name, p_price, p_category, p_stock FROM product_details_tb ORDER BY p_id"
            )
        products = cur.fetchall()
        for p in products:
            p["p_price"] = float(p["p_price"])
        return jsonify({"products": products})
    finally:
        cur.close()
        conn.close()


@app.route("/api/bills", methods=["POST"])
def create_bill():
    data = request.get_json() or {}
    cust_id = data.get("cust_id")
    items = data.get("items", [])

    if not cust_id or not items:
        return jsonify({"error": "Customer and at least one item are required"}), 400

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    try:
        conn.start_transaction()

        cur.execute("SELECT * FROM cust_details WHERE CUST_ID = %s", (cust_id,))
        cust = cur.fetchone()
        if not cust:
            conn.rollback()
            return jsonify({"error": "Customer not found"}), 404

        cur.execute(
            """
            INSERT INTO bill_summary_tb (cust_id, cust_full_name, cust_ph_number, total_bill_value)
            VALUES (%s, %s, %s, %s)
            """,
            (cust["CUST_ID"], cust["FULL_NAME"], cust["PH_NUMBER"], 0.00),
        )
        bill_id = cur.lastrowid

        total = 0.0
        receipt_items = []

        for item in items:
            p_id = int(item["p_id"])
            qty = int(item["quantity"])
            if qty <= 0:
                raise ValueError(f"Quantity must be positive for product ID {p_id}")

            cur.execute(
                "SELECT p_id, p_name, p_price, p_stock FROM product_details_tb WHERE p_id = %s FOR UPDATE",
                (p_id,),
            )
            prod = cur.fetchone()
            if not prod:
                raise ValueError(f"Product ID {p_id} not found")
            if prod["p_stock"] < qty:
                raise ValueError(
                    f"Insufficient stock for {prod['p_name']} (available: {prod['p_stock']})"
                )

            price = float(prod["p_price"])
            line_total = round(price * qty, 2)
            total = round(total + line_total, 2)

            cur.execute(
                "UPDATE product_details_tb SET p_stock = p_stock - %s WHERE p_id = %s",
                (qty, p_id),
            )
            cur.execute(
                """
                INSERT INTO bill_details_tb
                    (bill_id, c_id, c_full_name, c_address, c_ph_number, p_id, p_price, p_quantity)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    bill_id,
                    cust["CUST_ID"],
                    cust["FULL_NAME"],
                    cust["ADDRESS"] or "",
                    cust["PH_NUMBER"],
                    p_id,
                    price,
                    qty,
                ),
            )
            receipt_items.append(
                {
                    "p_id": p_id,
                    "p_name": prod["p_name"],
                    "p_price": price,
                    "quantity": qty,
                    "line_total": line_total,
                }
            )

        cur.execute(
            "UPDATE bill_summary_tb SET total_bill_value = %s WHERE bill_id = %s",
            (total, bill_id),
        )
        conn.commit()

        return jsonify(
            {
                "bill_id": bill_id,
                "customer": cust,
                "items": receipt_items,
                "total": total,
            }
        ), 201

    except ValueError as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    except mysql.connector.Error as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        cur.close()
        conn.close()

# Payment Gateway----
@app.route("/api/create-razorpay-order", methods=["POST"])
def create_razorpay_order():
    data = request.get_json()
    amount_inr = float(data.get("amount", 0))
    amount_paise = int(round(amount_inr * 100))  

    if amount_paise <= 0:
        return jsonify({"error": "Invalid amount"}), 400

    order = razorpay_client.order.create({
        "amount": amount_paise,
        "currency": "INR",
        "payment_capture": 1  # auto-capture payment in test mode
    })

    return jsonify({
        "order_id": order["id"],
        "amount": order["amount"],
        "currency": order["currency"],
        "key_id": RAZORPAY_KEY_ID
    })


@app.route("/api/verify-razorpay-payment", methods=["POST"])
def verify_razorpay_payment():
    data = request.get_json()
    params_dict = {
        "razorpay_order_id": data.get("razorpay_order_id"),
        "razorpay_payment_id": data.get("razorpay_payment_id"),
        "razorpay_signature": data.get("razorpay_signature")
    }

    try:
        razorpay_client.utility.verify_payment_signature(params_dict)
        # Signature is valid — here you can trigger your existing bill-saving SQL logic
        return jsonify({
            "status": "success",
            "payment_id": params_dict["razorpay_payment_id"]
        })
    except razorpay.errors.SignatureVerificationError:
        return jsonify({"status": "failed", "error": "Invalid payment signature"}), 400

if __name__ == "__main__":
    app.run(debug=True, port=5000)
