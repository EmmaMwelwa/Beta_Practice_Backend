
from typing import Sequence
from urllib.parse import urlparse

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from vuka.repositories.contents import ContentRepository
from vuka.models.content_pathway import ContentPathway
from vuka.repositories.content_pathway import ContentPathwayRepository
from vuka.schemas.content_pathway import ContentPathwayCreate, ContentPathwayUpdate

TRUSTED_MEDIA_DOMAINS = {
    "tiktok.com",
    "//www.tiktok.com",
    "youtube.com",
    "//www.youtube.com",
    "instagram.com",
    "//www.instagram.com",
}


class ContentPathwayService:
    def __init__(self, db: Session):
        self.repo = ContentPathwayRepository(db)

    def generate_pathway(self, schema: ContentPathwayCreate, db: Session) -> ContentPathway:
        content_repo = ContentRepository(self.repo.db)
        if not content_repo.get_by_id(schema.content_id):

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Parent Content ID {schema.content_id} does not exist."
            )
        data = {
        "content_id": int(schema.content_id),
        "external_media_url": str(schema.external_media_url),
        "media_description": str(schema.media_description),
        "date": schema.date
    }
        return self.repo.create(data)

    def retrieve_pathway(self, pathway_id: int):
        pathway = self.repo.get_by_id(pathway_id)
        if not pathway:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Content pathway with ID {pathway_id} not found.",
            )
        return pathway

    def get_user_guided_pathways(self, assessment_id: int):
        return self.repo.get_by_assessment(assessment_id)

    def modify_pathway(self, pathway_id: int, schema: ContentPathwayUpdate):
        self.retrieve_pathway(pathway_id) 
        if schema.external_media_url is not None:
            self._assert_trusted_url(str(schema.external_media_url))

        update_data = schema.model_dump(exclude_unset=True, mode="json")
        return self.repo.update(pathway_id, update_data)

    def remove_pathway(self, pathway_id: int):
        self.retrieve_pathway(pathway_id) 
        self.repo.delete(pathway_id)

    @staticmethod
    def assert_trusted_url(url: str):
        host = urlparse(url).netloc.lower()
        if host not in TRUSTED_MEDIA_DOMAINS:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"'{host}' is not a verified/trusted content source.",
            )