from typing import List, Optional, Union, Dict, Any

from sqlalchemy.orm import Session

from app.domain.models.item import Item
from app.domain.schemas.item import ItemCreate, ItemUpdate


def get_item(db: Session, item_id: int) -> Optional[Item]:
    """아이디로 아이템 조회"""
    return db.query(Item).filter(Item.id == item_id).first()


def get_items(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    filter_params: Optional[Dict[str, Any]] = None,
) -> List[Item]:
    """아이템 목록 조회"""
    query = db.query(Item)

    # 필터 적용
    if filter_params:
        for field, value in filter_params.items():
            if hasattr(Item, field) and value is not None:
                query = query.filter(getattr(Item, field) == value)

    return query.offset(skip).limit(limit).all()


def create_item(db: Session, item_data: ItemCreate) -> Item:
    """아이템 생성"""
    db_item = Item(**item_data.model_dump())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


def update_item(
    db: Session, item_id: int, item_data: Union[ItemUpdate, Dict[str, Any]]
) -> Optional[Item]:
    """아이템 업데이트"""
    db_item = get_item(db, item_id)
    if not db_item:
        return None

    # Pydantic 모델인 경우 딕셔너리로 변환
    update_data = (
        item_data
        if isinstance(item_data, dict)
        else item_data.model_dump(exclude_unset=True)
    )

    # 업데이트할 필드만 적용
    for field, value in update_data.items():
        if hasattr(db_item, field) and value is not None:
            setattr(db_item, field, value)

    db.commit()
    db.refresh(db_item)
    return db_item


def delete_item(db: Session, item_id: int) -> bool:
    """아이템 삭제"""
    db_item = get_item(db, item_id)
    if not db_item:
        return False

    db.delete(db_item)
    db.commit()
    return True
