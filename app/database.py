import os
from motor.motor_asyncio import AsyncIOMotorClient

MONGO_URL = os.environ.get("MONGO_URL", "mongodb://mongo_admin:password@mongo_db:27017")
client = AsyncIOMotorClient(MONGO_URL)
db = client.auth_books_db

books_collection = db.books
users_collection = db.users