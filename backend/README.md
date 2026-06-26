# Product Browsing Backend API

A high-performance product browsing backend API built with Python, FastAPI, and PostgreSQL. It demonstrates optimized cursor-based pagination for large datasets (~200,000 products) and fast data generation using batch inserts.

---

## Why Cursor Pagination instead of Offset Pagination?

### 1. Consistent Data (No Skipping or Duplicates under Concurrent Writes)
* **The Offset Problem**: If you are using offset-based pagination (`OFFSET 20 LIMIT 20`) and 50 new products are inserted into the database while a user is browsing page 1, all existing products are shifted forward. When the user loads page 2, they will see 20 products they already saw on page 1 (duplicates). If products are deleted, they will miss items.
* **The Cursor Solution**: Cursor pagination uses a stable, sequential checkpoint (a unique combination of `created_at` and `id`). By querying only records strictly older than the last seen item (`WHERE (created_at, id) < (last_created_at, last_id)`), newly inserted products appear "above" the cursor checkpoint and do not disrupt the ordering or result in duplicate/missing items.

### 2. O(1) Query Performance (Scalability)
* **The Offset Problem**: As page numbers increase, `OFFSET` queries become slower. To perform `OFFSET 150000 LIMIT 20`, the database must scan and sort all 150,000 preceding rows, only to discard them and return the last 20. This causes query execution time to scale linearly `O(N)` with page depth.
* **The Cursor Solution**: Cursor pagination relies on indexing. Using the composite indexes:
  * `idx_products_cursor` on `(created_at DESC, id DESC)`
  * `idx_products_category_cursor` on `(category, created_at DESC, id DESC)`
  
  The database performs an **Index Scan** to jump directly to the cursor checkpoint. It reads only the next `limit + 1` rows directly, resulting in constant `O(1)` time complexity regardless of how deep the user paginates.

---

## Project Structure

```
/
├── main.py             # FastAPI App instance and endpoint registration
├── db.py               # Database connection pool and schema initialization
├── config.py           # Dotenv configuration loading and constants
├── models.py           # Pydantic validation/response schemas
├── seed.py             # Bulk seed script (inserts 200,000 rows in seconds)
├── routes/
│   ├── __init__.py
│   ├── products.py     # Product browsing endpoint logic with cursor-based SQL
│   └── categories.py   # Category list endpoint
├── .env.example        # Environment variables configuration template
├── requirements.txt    # Python dependencies list
└── README.md           # Documentation
```

---

## Local Setup

### 1. Clone the repository and navigate to the root folder
Ensure you are in the project folder:
```bash
cd backend
```

### 2. Create and Activate a Virtual Environment
```bash
# Create a virtual environment
python -m venv venv

# Activate the virtual environment:
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Windows (Command Prompt):
.\venv\Scripts\activate.bat
# macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env` and fill in your actual PostgreSQL credentials:
```bash
cp .env.example .env
```
Open `.env` and update the connection URL:
```ini
DATABASE_URL=postgresql://<user>:<password>@<host>:<port>/<dbname>
```
For example, to run locally:
```ini
DATABASE_URL=postgresql://postgres:mysecretpassword@localhost:5432/product_catalog
```

---

## Running the Seed Script

The seeding script generates **200,000 mock products** randomized across the 8 categories, priced between $5.00 and $999.99, and distributed randomly across the last 2 years. It uses `execute_values` from `psycopg2` to perform bulk insertions of **1,000 rows per batch**, completing the seed in seconds.

To seed your database:
```bash
python seed.py
```

*Expected output:*
```text
Setting up database schema (table and indexes)...
Starting seed process of 200,000 products...
Progress: Inserted 10,000 / 200,000 products...
Progress: Inserted 20,000 / 200,000 products...
...
Progress: Inserted 200,000 / 200,000 products...
Database seeding completed successfully!
```

---

## Running the API Server

Start the local FastAPI development server using `uvicorn`:
```bash
uvicorn main:app --reload
```
The API will be available at `http://127.0.0.1:8000`. You can access the interactive Swagger documentation at `http://127.0.0.1:8000/docs`.

---

## Example API Requests and Responses

### 1. Health Check
* **Request**: `GET /health`
* **Response**:
```json
{
  "status": "ok"
}
```

### 2. List Categories
* **Request**: `GET /categories`
* **Response**:
```json
[
  "Electronics",
  "Clothing",
  "Books",
  "Food",
  "Sports",
  "Furniture",
  "Toys",
  "Beauty"
]
```

### 3. List Products (First Page)
* **Request**: `GET /products?limit=2`
* **Response**:
```json
{
  "data": [
    {
      "id": 194883,
      "name": "Product #63124",
      "category": "Electronics",
      "price": 142.50,
      "created_at": "2026-06-25T17:00:15+00:00",
      "updated_at": "2026-06-25T17:00:15+00:00"
    },
    {
      "id": 182410,
      "name": "Product #48291",
      "category": "Furniture",
      "price": 890.99,
      "created_at": "2026-06-25T16:58:32+00:00",
      "updated_at": "2026-06-25T16:58:32+00:00"
    }
  ],
  "next_cursor": "eyJjcmVhdGVkX2F0IjogIjIwMjYtMDYtMjVUMTY6NTg6MzIrMDA6MDAiLCAiaWQiOiAxODI0MTB9",
  "has_more": true
}
```

### 4. List Products (Next Page using `next_cursor`)
* **Request**: `GET /products?limit=2&cursor=eyJjcmVhdGVkX2F0IjogIjIwMjYtMDYtMjVUMTY6NTg6MzIrMDA6MDAiLCAiaWQiOiAxODI0MTB9`
* **Response**:
```json
{
  "data": [
    {
      "id": 15642,
      "name": "Product #19283",
      "category": "Electronics",
      "price": 220.00,
      "created_at": "2026-06-25T16:55:00+00:00",
      "updated_at": "2026-06-25T16:55:00+00:00"
    },
    {
      "id": 83452,
      "name": "Product #92841",
      "category": "Books",
      "price": 14.99,
      "created_at": "2026-06-25T16:50:12+00:00",
      "updated_at": "2026-06-25T16:50:12+00:00"
    }
  ],
  "next_cursor": "eyJjcmVhdGVkX2F0IjogIjIwMjYtMDYtMjVUMTY6NTB6MTIrMDA6MDAiLCAiaWQiOiA4MzQ1Mn0=",
  "has_more": true
}
```
