from datetime import datetime
from typing import Optional, Annotated

from pydantic import BaseModel, Field, ConfigDict


# 공통 속성을 가진 베이스 모델
class ItemBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    title: Annotated[str, Field(description="아이템 제목", examples=["마우스"])]
    description: Annotated[
        Optional[str],
        Field(
            default=None, description="아이템 설명", examples=["무선 블루투스 마우스"]
        ),
    ]
    price: Annotated[float, Field(ge=0, description="아이템 가격", examples=[29.99])]
    is_active: Annotated[
        bool, Field(default=True, description="활성화 상태", examples=[True])
    ]


# 아이템 생성 시 필요한 스키마
class ItemCreate(ItemBase):
    pass


# 아이템 업데이트 시 사용되는 스키마
class ItemUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    is_active: Optional[bool] = None


# 응답으로 반환되는 스키마
class ItemResponse(ItemBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
