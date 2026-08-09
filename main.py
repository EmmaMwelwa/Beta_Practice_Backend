from fastapi import FastAPI
from dotenv import load_dotenv
from vuka.database import init_db
from vuka.routers import registration, onboarding
from vuka.routers import admin


load_dotenv()

app = FastAPI(title="Beta Backend")

app.include_router(registration.router, prefix="/registration")
app.include_router(onboarding.router, prefix="/onboarding")
app.include_router(admin.router, prefix="/admin")
init_db()