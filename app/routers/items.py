from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from app.routers.auth import RoleChecker, User

router = APIRouter(
    prefix="/items",
    tags=["items"],
    responses={404: {"description": "Not found"}},
)

# Mock Database
db_items = [
    {"id": 1, "name": "Item One", "description": "This is item one"},
    {"id": 2, "name": "Item Two", "description": "This is item two"},
]

# Pydantic Schemas for validation and serialization
class ItemBase(BaseModel):
    name: str
    description: Optional[str] = None

class ItemCreate(ItemBase):
    pass

class Item(ItemBase):
    id: int

@router.get("/", response_model=List[Item])
async def read_items(skip: int = 0, limit: int = 100):
    """Retrieve items with optional pagination."""
    return db_items[skip : skip + limit]

@router.get("/{item_id}", response_model=Item)
async def read_item(item_id: int):
    """Get a single item by its ID."""
    for item in db_items:
        if item["id"] == item_id:
            return item
    raise HTTPException(status_code=404, detail="Item not found")

@router.post("/", response_model=Item, status_code=201)
async def create_item(
    item: ItemCreate,
    current_user: User = Depends(RoleChecker(["Admin"]))
):
    """Create a new item and append to the mock database. Restricted to Admin."""
    new_id = max(i["id"] for i in db_items) + 1 if db_items else 1
    new_item = {"id": new_id, **item.model_dump()}
    db_items.append(new_item)
    return new_item
