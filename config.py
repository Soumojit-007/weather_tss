import os
from dotenv import load_dotenv
load_dotenv()

RAZORPAY_KEY = os.getenv("RAZOR_API_KEY")
RAZORPAY_SECRET = os.getenv("RAZOR_API_SECRET")
MONGO_URI = os.getenv("MONGO_URI")
SECRET_KEY = os.getenv("SECRET_KEY")
