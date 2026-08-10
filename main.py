from fastapi import FastAPI
from dotenv import load_dotenv
from vuka.database import init_db
from vuka.routers import registration
from vuka.routers import onboarding
from vuka.routers import admin
from vuka.routers import contents
from vuka.routers import content_pathway
from vuka.routers import opportunity_recommendation
from vuka.routers import admin
from vuka.models.verifiedassessment import VerifiedAssessment 
from vuka.routers.verifiedassessment import router as verified_assessment_router
from vuka.models.userprogress import UserProgress
from vuka.routers.userprogress import router as user_progress_router

app = FastAPI(title="Vuka API")
load_dotenv()

app.include_router(registration.router, prefix="/registration")
app.include_router(onboarding.router, prefix="/onboarding")
app.include_router(admin.router, prefix="/admin")
app.include_router(contents.router, prefix="/contents")
app.include_router(content_pathway.router, prefix="/content_pathway")
app.include_router(opportunity_recommendation.router, prefix="/opportunities")
app.include_router(verified_assessment_router)
app.include_router(user_progress_router)
init_db()

@app.get("/")
def read_root():
    return {"message": "Welcome to the Vuka API backend!"}
