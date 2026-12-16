from fastapi import FastAPI
from app.config import get_settings
from app.api.routes import router

settings = get_settings()
app = FastAPI(title=settings.app_name, version="0.1.0", description="Synthetic-data digital health AI engineering demonstration.")
app.include_router(router)

@app.get("/")
def root():
    return {"name":settings.app_name,"docs":"/docs","api_prefix":"/v1","notice":"Synthetic-data demonstration only; not clinical decision support."}
