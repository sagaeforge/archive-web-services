from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
def health_check():
    """
    서버의 상태를 확인하는 엔드포인트
    """
    return {"status": "healthy", "message": "서버가 정상적으로 동작 중입니다."}
