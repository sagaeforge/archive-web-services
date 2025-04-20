from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Path
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from pathlib import Path as PathLib

from app.infrastructure.db import get_db
from app.infrastructure.storage.storage import FileStorage, FileStorageFactory
from app.domain.services.markdown_service import MarkdownService
from app.schemas.markdown import (
    MarkdownFileResponse,
    MarkdownFileCreate,
    MarkdownFileUpdate,
)
from app.domain.models.user import User
from app.api.dependencies.auth import get_current_active_user


router = APIRouter()


# 의존성 주입
def get_file_storage(
    current_user: User = Depends(get_current_active_user),
) -> FileStorage:
    """파일 스토리지 객체 제공"""
    return FileStorageFactory.create_storage(current_user=current_user)


def get_markdown_service(
    db: Session = Depends(get_db), file_storage: FileStorage = Depends(get_file_storage)
) -> MarkdownService:
    """마크다운 서비스 객체 제공"""
    return MarkdownService(db, file_storage)


@router.post("/upload/markdown", response_model=MarkdownFileResponse)
async def upload_markdown_file(
    file: UploadFile = File(...),
    service: MarkdownService = Depends(get_markdown_service),
    current_user: User = Depends(get_current_active_user),
):
    """
    마크다운 파일 업로드 - 그래프 방식
    """
    try:
        # 파일 이름 확인
        if not file.filename:
            raise HTTPException(status_code=400, detail="File has no name")

        # 안전한 파일명으로 변환
        safe_filename = file.filename
        for char in '<>:"/\\|?*':
            safe_filename = safe_filename.replace(char, "_")

        # 파일 경로 설정 (그래프 방식에서는 파일명만 사용, 폴더 구조 없음)
        file_path = f"/{safe_filename}"

        # 경로 정규화
        file_path = file_path.replace("\\", "/")

        print(f"업로드 파일 경로: {file_path}")

        # 파일 콘텐츠 읽기
        content = await file.read()

        # 파일 인코딩 확인 및 텍스트로 변환
        try:
            file_content = content.decode("utf-8")
        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="Invalid file encoding. Only UTF-8 is supported.",
            )

        # 마크다운 파일 생성
        file_data = MarkdownFileCreate(
            path=file_path, name=safe_filename, content=file_content
        )

        result = service.create_file(file_data)
        return result
    except Exception as e:
        print(f"파일 업로드 오류: {type(e).__name__}: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/upload/markdown/batch", response_model=List[Dict[str, Any]])
async def upload_multiple_markdown_files(
    files: List[UploadFile] = File(...),
    service: MarkdownService = Depends(get_markdown_service),
    current_user: User = Depends(get_current_active_user),
):
    """
    여러 마크다운 파일 일괄 업로드 - 그래프 방식
    """
    try:
        results = []

        for file in files:
            try:
                # 파일 이름 확인
                if not file.filename:
                    results.append({"error": "File has no name"})
                    continue

                # 안전한 파일명으로 변환
                safe_filename = file.filename
                for char in '<>:"/\\|?*':
                    safe_filename = safe_filename.replace(char, "_")

                # 파일 경로 설정 (그래프 방식에서는 파일명만 사용)
                file_path = f"/{safe_filename}"

                # 파일 경로 정규화 - 백슬래시를 슬래시로 변환
                file_path = file_path.replace("\\", "/")

                # 파일 콘텐츠 읽기
                content = await file.read()

                # 파일 인코딩 확인 및 텍스트로 변환
                try:
                    file_content = content.decode("utf-8")
                except UnicodeDecodeError:
                    # 오류가 있는 파일은 건너뛰고 오류 정보 추가
                    results.append(
                        {
                            "name": safe_filename,
                            "path": file_path,
                            "error": "Invalid file encoding. Only UTF-8 is supported.",
                        }
                    )
                    continue

                # 마크다운 파일 생성
                file_data = MarkdownFileCreate(
                    path=file_path, name=safe_filename, content=file_content
                )

                result = service.create_file(file_data)
                results.append(result)
            except Exception as e:
                # 오류가 발생해도 계속 진행
                results.append(
                    {
                        "name": (
                            file.filename if "file.filename" in locals() else "unknown"
                        ),
                        "path": (
                            file_path
                            if "file_path" in locals()
                            else f"/{file.filename if 'file.filename' in locals() else 'unknown'}"
                        ),
                        "error": str(e),
                    }
                )

        return results
    except Exception as e:
        print(f"일괄 파일 업로드 오류: {type(e).__name__}: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/upload/markdown/{file_path:path}", response_model=MarkdownFileResponse)
async def update_markdown_file_upload(
    file_path: str = Path(..., description="마크다운 파일 경로"),
    file: UploadFile = File(...),
    service: MarkdownService = Depends(get_markdown_service),
    current_user: User = Depends(get_current_active_user),
):
    """
    파일 업로드 방식으로 마크다운 파일 업데이트
    """
    try:
        # 파일 이름 확인
        if not file.filename:
            raise HTTPException(status_code=400, detail="File has no name")

        # 파일 경로 정규화 - 백슬래시를 슬래시로 변환
        normalized_file_path = file_path.replace("\\", "/")

        # 파일 콘텐츠 읽기
        content = await file.read()

        # 파일 인코딩 확인 및 텍스트로 변환
        try:
            file_content = content.decode("utf-8")
        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="Invalid file encoding. Only UTF-8 is supported.",
            )

        # 기존 파일 경로 사용
        result = service.update_file(
            normalized_file_path, MarkdownFileUpdate(content=file_content)
        )

        if not result:
            raise HTTPException(status_code=404, detail="File not found")

        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
