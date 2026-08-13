from fastapi import FastAPI
from dotenv import load_dotenv
from database import Base, engine
from vuka.routers.content_pathway import router as pathway_router
from vuka.routers.contents import router as content_router
from vuka.routers.userprogress import router as progress_router
from vuka.routers.verifiedassessment import router as assessment_router


load_dotenv()

app = FastAPI(title="Vuka API")
app.include_router(content_router)
app.include_router(pathway_router)
app.include_router(progress_router)
app.include_router(assessment_router)



Base.metadata.create_all(bind=engine)