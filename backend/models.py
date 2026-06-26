from pydantic import BaseModel
from decimal import Decimal
from datetime import datetime
from typing import List, Optional

class ProductResponse(BaseModel):
    id: int
    name: str
    category: str
    price: Decimal
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ProductListResponse(BaseModel):
    data: List[ProductResponse]
    next_cursor: Optional[str] = None
    has_more: bool
