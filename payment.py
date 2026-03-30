import razorpay
from config import RAZORPAY_KEY, RAZORPAY_SECRET

# Safety check
if not RAZORPAY_KEY or not RAZORPAY_SECRET:
    raise Exception("Razorpay keys not loaded. Check .env file.")

client = razorpay.Client(auth=(RAZORPAY_KEY, RAZORPAY_SECRET))


def create_order(amount):
    return client.order.create({
        "amount": amount,
        "currency": "INR",
        "payment_capture": 1
    })


def verify_signature(data):
    try:
        client.utility.verify_payment_signature(data)
        return True
    except razorpay.errors.SignatureVerificationError:
        return False