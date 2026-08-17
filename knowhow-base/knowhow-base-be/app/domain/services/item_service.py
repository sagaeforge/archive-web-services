from typing import List, Optional, Dict, Any

from sqlalchemy.orm import Session

from app.domain.schemas.item import ItemCreate, ItemUpdate, ItemResponse
from app.infrastructure.repositories import (
    get_item,
    get_items,
    create_item,
    update_item,
    delete_item,
)


class ItemService:
    @staticmethod
    async def get_item(item_id: int, db: Session) -> Optional[ItemResponse]:
        """아이템 조회"""
        item = get_item(db, item_id)
        if item:
            return ItemResponse.model_validate(item)
        return None

    @staticmethod
    async def get_items(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        filter_params: Optional[Dict[str, Any]] = None,
    ) -> List[ItemResponse]:
        """아이템 목록 조회"""
        items = get_items(db, skip, limit, filter_params)
        return [ItemResponse.model_validate(item) for item in items]

    @staticmethod
    async def create_item(item_data: ItemCreate, db: Session) -> ItemResponse:
        """아이템 생성"""
        item = create_item(db, item_data)
        return ItemResponse.model_validate(item)

    @staticmethod
    async def update_item(
        item_id: int, item_data: ItemUpdate, db: Session
    ) -> Optional[ItemResponse]:
        """아이템 업데이트"""
        item = update_item(db, item_id, item_data)
        if item:
            return ItemResponse.model_validate(item)
        return None

    @staticmethod
    async def delete_item(item_id: int, db: Session) -> bool:
        """아이템 삭제"""
        return delete_item(db, item_id)
