import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/postgres")

CATEGORIES = [
    "Electronics",
    "Clothing",
    "Books",
    "Food",
    "Sports",
    "Furniture",
    "Toys",
    "Beauty"
]

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100
