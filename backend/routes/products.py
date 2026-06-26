import base64
import json
from datetime import datetime
from typing import Optional
from decimal import Decimal
from fastapi import APIRouter, HTTPException, Query
from config import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE
from db import get_database_connection
from models import ProductListResponse, ProductResponse

router = APIRouter()

def encode_cursor(last_created_at: datetime, last_id: int) -> str:
    cursor_dict = {
        "created_at": last_created_at.isoformat(),
        "id": last_id
    }
    cursor_json = json.dumps(cursor_dict)
    cursor_bytes = cursor_json.encode("utf-8")
    base64_bytes = base64.b64encode(cursor_bytes)
    return base64_bytes.decode("utf-8")

def decode_cursor(cursor_str: str) -> tuple[datetime, int]:
    try:
        base64_bytes = cursor_str.encode("utf-8")
        cursor_bytes = base64.b64decode(base64_bytes)
        cursor_json = cursor_bytes.decode("utf-8")
        cursor_dict = json.loads(cursor_json)
        
        last_created_at = datetime.fromisoformat(cursor_dict["created_at"])
        last_id = int(cursor_dict["id"])
        return last_created_at, last_id
    except Exception as error:
        raise ValueError("Invalid cursor format") from error

def map_database_row_to_product(row) -> ProductResponse:
    return ProductResponse(
        id=row[0],
        name=row[1],
        category=row[2],
        price=Decimal(str(row[3])),
        created_at=row[4],
        updated_at=row[5]
    )

@router.get("", response_model=ProductListResponse)
def get_products(
    category: Optional[str] = Query(None, description="Filter products by category name"),
    cursor: Optional[str] = Query(None, description="Base64 encoded cursor for pagination"),
    limit: int = Query(DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE, description="Number of products to return")
):
    last_created_at = None
    last_id = None

    if cursor is not None:
        try:
            last_created_at, last_id = decode_cursor(cursor)
        except ValueError as error:
            raise HTTPException(status_code=400, detail="Invalid cursor parameter provided.") from error

    with get_database_connection() as connection:
        with connection.cursor() as db_cursor:
            
            query_limit = limit + 1
            
            if category is not None:
                if cursor is not None:
                    query_string = """
                    SELECT id, name, category, price, created_at, updated_at
                    FROM products
                    WHERE category = %s AND (created_at, id) < (%s, %s)
                    ORDER BY created_at DESC, id DESC
                    LIMIT %s;
                    """
                    query_params = (category, last_created_at, last_id, query_limit)
                else:
                    query_string = """
                    SELECT id, name, category, price, created_at, updated_at
                    FROM products
                    WHERE category = %s
                    ORDER BY created_at DESC, id DESC
                    LIMIT %s;
                    """
                    query_params = (category, query_limit)
            else:
                if cursor is not None:
                    query_string = """
                    SELECT id, name, category, price, created_at, updated_at
                    FROM products
                    WHERE (created_at, id) < (%s, %s)
                    ORDER BY created_at DESC, id DESC
                    LIMIT %s;
                    """
                    query_params = (last_created_at, last_id, query_limit)
                else:
                    query_string = """
                    SELECT id, name, category, price, created_at, updated_at
                    FROM products
                    ORDER BY created_at DESC, id DESC
                    LIMIT %s;
                    """
                    query_params = (query_limit,)

            db_cursor.execute(query_string, query_params)
            
            database_rows = db_cursor.fetchall()

    products_list = [map_database_row_to_product(row) for row in database_rows]

    if len(products_list) > limit:
        has_more = True
        page_products_data = products_list[:limit]
        
        last_product_on_page = page_products_data[-1]
        next_page_cursor = encode_cursor(last_product_on_page.created_at, last_product_on_page.id)
    else:
        has_more = False
        page_products_data = products_list
        next_page_cursor = None

    return ProductListResponse(
        data=page_products_data,
        next_cursor=next_page_cursor,
        has_more=has_more
    )
