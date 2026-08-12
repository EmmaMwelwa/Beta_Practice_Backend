from typing import List
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from database import get_db
from vuka.schemas.contents import ContentCreate, ContentResponse, ContentUpdate
from vuka.services.contents import ContentService, AllowedSites  # Added AllowedSites import

router = APIRouter(prefix="/contents", tags=["Contents"])


def get_service(db: Session = Depends(get_db)) -> ContentService:
    return ContentService(db)


@router.post("/serper", response_model=List[ContentResponse], status_code=status.HTTP_201_CREATED)
def fetch_and_save_serper(
    query: str = Query(..., min_length=1),
    site: AllowedSites = Query(..., description="choose an option)"),
    service: ContentService = Depends(get_service),
):
    return service.fetch_and_save_from_serper(query=query, site=site)


@router.post("/youtube", response_model=List[ContentResponse], status_code=status.HTTP_201_CREATED)
def fetch_and_save_youtube(
    query: str = Query(..., min_length=1),
    service: ContentService = Depends(get_service),
):
    return service.fetch_and_save_from_youtube(query=query, site=site)


@router.get("/{content_id}", response_model=ContentResponse)
def get_content(
    content_id: int,
    service: ContentService = Depends(get_service),
):
    return service.get_by_id(content_id)


@router.get("", response_model=List[ContentResponse])
def list_contents(
    skip: int = 0,
    limit: int = 50,
    service: ContentService = Depends(get_service),
):
    return service.get_all(skip, limit)


@router.put("/{content_id}", response_model=ContentResponse)
def update_content(
    content_id: int,
    payload: ContentUpdate,
    service: ContentService = Depends(get_service),
):
    return service.update(content_id, payload)


@router.delete("/{content_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_content(
    content_id: int,
    service: ContentService = Depends(get_service),
):
    service.delete(content_id)
    return None
