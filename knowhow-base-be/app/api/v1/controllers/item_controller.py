from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.domain.schemas.item import ItemCreate, ItemUpdate, ItemResponse
from app.domain.services import ItemService

router = APIRouter()


@router.get("/items/{item_id}", response_model=ItemResponse)
async def read_item(item_id: int, db: Session = Depends(get_db)):
    """아이템 상세 조회"""
    item = await ItemService.get_item(item_id, db)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@router.get("/items", response_model=List[ItemResponse])
async def read_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """아이템 목록 조회"""
    items = await ItemService.get_items(db=db, skip=skip, limit=limit)
    return items


@router.post("/items", response_model=ItemResponse, status_code=201)
async def create_item(item: ItemCreate, db: Session = Depends(get_db)):
    """아이템 생성"""
    return await ItemService.create_item(item, db)


@router.put("/items/{item_id}", response_model=ItemResponse)
async def update_item(item_id: int, item: ItemUpdate, db: Session = Depends(get_db)):
    """아이템 업데이트"""
    updated_item = await ItemService.update_item(item_id, item, db)
    if updated_item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return updated_item


@router.delete("/items/{item_id}", status_code=204)
async def delete_item(item_id: int, db: Session = Depends(get_db)):
    """아이템 삭제"""
    success = await ItemService.delete_item(item_id, db)
    if not success:
        raise HTTPException(status_code=404, detail="Item not found")
    return None
