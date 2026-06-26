from fastapi import APIRouter
from typing import List
from config import CATEGORIES

router = APIRouter()

@router.get("", response_model=List[str])
def get_all_categories():
    return CATEGORIES
