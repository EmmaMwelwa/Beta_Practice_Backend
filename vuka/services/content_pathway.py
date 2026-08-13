from urllib.parse import urlparse
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from vuka.repositories.content import ContentRepository
from vuka.repositories.content_pathway import ContentPathwayRepository
from vuka.models.content_pathway import ContentPathway
from vuka.schemas.content_pathway import ContentPathwayCreate, ContentPathwayUpdate
from vuka.services.contents import AllowedSites  


class ContentPathwayService:
    def __init__(self, db: Session):
        self.repo = ContentPathwayRepository(db)
        self.content_repo = ContentRepository(db)

    @staticmethod
    def _assert_trusted_url(url: str):
        host = urlparse(url).netloc.lower()
        allowed = {site.value for site in AllowedSites}
        if not any(host == d or host.endswith(f".{d}") for d in allowed):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"'{host}' is not a verified/trusted content source.",
            )

    def generate_pathway(self, schema: ContentPathwayCreate) -> ContentPathway:
        if not self.content_repo.get_by_id(schema.content_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Parent Content ID {schema.content_id} does not exist.",
            )
        self._assert_trusted_url(str(schema.external_media_url))  

        data = {
            "content_id": schema.content_id,
            "user_id": schema.user_id, 
            "external_media_url": str(schema.external_media_url),
            "media_description": schema.media_description,
            "date": schema.date,
        }
        return self.repo.create(data)

    def retrieve_pathway(self, pathway_id: int) -> ContentPathway:
        pathway = self.repo.get_by_id(pathway_id)
        if not pathway:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Content pathway with ID {pathway_id} not found.",
            )
        return pathway

    def get_user_pathways(self, user_id: int):
        return self.repo.get_by_user(user_id)

    def modify_pathway(self, pathway_id: int, schema: ContentPathwayUpdate):
        self.retrieve_pathway(pathway_id)
        if schema.external_media_url is not None:
            self._assert_trusted_url(str(schema.external_media_url)) 
        update_data = schema.model_dump(exclude_unset=True, mode="json")
        return self.repo.update(pathway_id, update_data)

    def remove_pathway(self, pathway_id: int):
        self.retrieve_pathway(pathway_id)
        self.repo.delete(pathway_id)