from fastapi import FastAPI
from contextlib import asynccontextmanager
from db import initialize_database_pool, close_database_pool
from routes.products import router as products_router
from routes.categories import router as categories_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 Initializing database pool...")
    initialize_database_pool()
    print("✅ Database pool initialized! App is ready.")
    yield
    close_database_pool()

app = FastAPI(
    title="Product Browsing API",
    description="A high-performance product browsing API built with FastAPI and PostgreSQL.",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(products_router, prefix="/products", tags=["Products"])
app.include_router(categories_router, prefix="/categories", tags=["Categories"])

@app.get("/health", tags=["Health"])
def check_service_health():
    return {"status": "ok"}
