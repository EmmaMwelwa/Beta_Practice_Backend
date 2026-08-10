from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from typing import List
from vuka.database import get_db 
from vuka.models.content_pathway import ContentPathway
from vuka.services.content_pathway import ContentPathwayService
from vuka.schemas.content_pathway import (
    ContentPathwayCreate, 
    ContentPathwayUpdate, 
    ContentPathwayResponse
)

router = APIRouter(prefix="/content_pathway", tags=["Content Pathways"])


def get_pathway_service(db: Session = Depends(get_db)):
    return ContentPathwayService(db)


@router.post("", response_model=ContentPathwayResponse, status_code=status.HTTP_201_CREATED)
def create_pathway(pathway_in: ContentPathwayCreate, service: ContentPathwayService = Depends(get_pathway_service), db: Session = Depends(get_db)):
    return service.generate_pathway(pathway_in, db)




@router.get("/{content_pathway_id}", response_model=ContentPathwayResponse)
def get_pathway(content_pathway_id: int,db: Session = Depends(get_db)):
    db_service = db.query(ContentPathway)
    if not db_service:
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, detail = "content pathway not found")
    return db_service





@router.patch("/{content_pathway_id}", response_model=ContentPathwayResponse)
def update_pathway(
    content_pathway_id: int, 
    payload: ContentPathwayUpdate, 
    service: ContentPathwayService = Depends(get_pathway_service)
):
    return service.modify_pathway(content_pathway_id, payload)



@router.delete("/{content_pathway_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_pathway(
    content_pathway_id: int,
    service: ContentPathwayService = Depends(get_pathway_service)
):
    service.remove_pathway(content_pathway_id)
    return None
