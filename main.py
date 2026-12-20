from fastapi import FastAPI
from app.routes.users import router as users_router
from app.routes.teams import router as teams_router
from app.routes.auth import router as auth_router
from app.routes.incidents import router as incident_router
from app.exceptions import AppException
from app.exception_handlers import app_exception_handler
from app.logging_config import configure_logging

configure_logging()
app = FastAPI(title="Incident Management Platform")

app.add_exception_handler(AppException,app_exception_handler)
app.include_router(auth_router)
app.include_router(teams_router)
app.include_router(users_router)
app.include_router(incident_router)

@app.get("/health")
def health_check():
    return {"status":"UP"}
