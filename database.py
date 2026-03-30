from pymongo import MongoClient
from config import MONGO_URI

client = MongoClient(MONGO_URI)
db = client["weather_app"]  # Database name

users_collection = db["users"]  # Collection for user data
