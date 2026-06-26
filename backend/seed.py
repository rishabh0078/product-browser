import sys
import random
from datetime import datetime, timedelta, timezone
from psycopg2.extras import execute_values
from db import get_database_connection, setup_database_schema
from config import CATEGORIES

TOTAL_PRODUCTS_TO_SEED = 200000
BATCH_SIZE = 1000
PROGRESS_REPORT_INTERVAL = 10000
MIN_PRICE = 5.00
MAX_PRICE = 999.99
DAYS_IN_TWO_YEARS = 2 * 365

def generate_random_timestamp():
    current_time = datetime.now(timezone.utc)
    earliest_time = current_time - timedelta(days=DAYS_IN_TWO_YEARS)
    
    total_seconds_span = int((current_time - earliest_time).total_seconds())
    random_seconds_offset = random.randint(0, total_seconds_span)
    
    return earliest_time + timedelta(seconds=random_seconds_offset)

def seed_database_with_products():
    print("Setting up database schema (table and indexes)...")
    setup_database_schema()
    
    print(f"Starting seed process of {TOTAL_PRODUCTS_TO_SEED} products...")
    
    insert_products_query = """
    INSERT INTO products (name, category, price, created_at, updated_at)
    VALUES %s
    """
    
    total_rows_inserted = 0
    current_batch_rows = []
    
    with get_database_connection() as db_connection:
        with db_connection.cursor() as db_cursor:
            
            for index in range(1, TOTAL_PRODUCTS_TO_SEED + 1):
                product_name = f"Product #{random.randint(10000, 99999)}"
                product_category = random.choice(CATEGORIES)
                
                product_price = round(random.uniform(MIN_PRICE, MAX_PRICE), 2)
                
                product_created_at = generate_random_timestamp()
                product_updated_at = product_created_at
                
                current_batch_rows.append((
                    product_name,
                    product_category,
                    product_price,
                    product_created_at,
                    product_updated_at
                ))
                
                if len(current_batch_rows) == BATCH_SIZE:
                    execute_values(
                        db_cursor,
                        insert_products_query,
                        current_batch_rows
                    )
                    total_rows_inserted += len(current_batch_rows)
                    current_batch_rows = []
                    
                    if total_rows_inserted % PROGRESS_REPORT_INTERVAL == 0:
                        print(f"Progress: Inserted {total_rows_inserted:,} / {TOTAL_PRODUCTS_TO_SEED:,} products...")
            
            if current_batch_rows:
                execute_values(
                    db_cursor,
                    insert_products_query,
                    current_batch_rows
                )
                total_rows_inserted += len(current_batch_rows)
                print(f"Progress: Inserted {total_rows_inserted:,} / {TOTAL_PRODUCTS_TO_SEED:,} products...")
            
            db_connection.commit()
            
    print("Database seeding completed successfully!")

if __name__ == "__main__":
    seed_database_with_products()
