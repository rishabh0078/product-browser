import psycopg2
from psycopg2.pool import ThreadedConnectionPool
from contextlib import contextmanager
from config import DATABASE_URL

database_connection_pool = None

def initialize_database_pool():
    global database_connection_pool
    if database_connection_pool is None:
        database_connection_pool = ThreadedConnectionPool(
            minconn=1,
            maxconn=20,
            dsn=DATABASE_URL
        )

@contextmanager
def get_database_connection():
    if database_connection_pool is None:
        initialize_database_pool()
    
    connection_instance = database_connection_pool.getconn()
    try:
        yield connection_instance
    finally:
        database_connection_pool.putconn(connection_instance)

def close_database_pool():
    global database_connection_pool
    if database_connection_pool is not None:
        database_connection_pool.closeall()
        database_connection_pool = None

def setup_database_schema():
    create_table_query = """
    CREATE TABLE IF NOT EXISTS products (
        id SERIAL PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        category VARCHAR(100) NOT NULL,
        price NUMERIC(10, 2) NOT NULL,
        created_at TIMESTAMPTZ DEFAULT NOW() NOT NULL,
        updated_at TIMESTAMPTZ DEFAULT NOW() NOT NULL
    );
    """
    
    create_cursor_index_query = """
    CREATE INDEX IF NOT EXISTS idx_products_cursor ON products (created_at DESC, id DESC);
    """
    
    create_category_index_query = """
    CREATE INDEX IF NOT EXISTS idx_products_category_cursor ON products (category, created_at DESC, id DESC);
    """
    
    with get_database_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(create_table_query)
            cursor.execute(create_cursor_index_query)
            cursor.execute(create_category_index_query)
        connection.commit()
