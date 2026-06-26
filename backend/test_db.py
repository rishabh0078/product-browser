from db import get_database_connection

try:
    with get_database_connection() as conn:
        print("✅ Database connected successfully!")
except Exception as e:
    print("❌ Failed to connect to the database:")
    print(e)
