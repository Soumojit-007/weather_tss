from database import users_collection
import bcrypt

def create_user(email,password):
    hashed = bcrypt.hashpw(password.encode() , bcrypt.gensalt())

    users_collection.insert_one({
        "email" : email,
        "password" : hashed,
        "is_paid" : False
    })

def get_user(email):
    return users_collection.find_one({"email" : email})
    
def verify_user(email , password):
    user = get_user(email)
    if not user:
        return False
    return bcrypt.checkpw(password.encode() , user["password"])

def mark_user_paid(email):
    users_collection.update_one({"email":email},{"$set":{"is_paid":True}})