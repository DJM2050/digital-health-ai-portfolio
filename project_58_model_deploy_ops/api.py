from fastapi import FastAPI,HTTPException
from .deployment import verify_local_artifact

def create_app(model_root:str|None=None,artifact_path:str|None=None,expected_sha256:str|None=None):
    app=FastAPI(title="Project 58 — Model Deployment Operations",version="0.1.0")
    @app.get("/health/live")
    def live():return {"status":"ok","service":"project-58","model_loaded":False}
    @app.get("/health/ready")
    def ready():
        if not model_root or not artifact_path or not expected_sha256:
            raise HTTPException(status_code=503,detail={"ready":False,"reason":"model_artifact_not_configured"})
        result=verify_local_artifact(model_root,artifact_path,expected_sha256)
        if not result["ready"]:raise HTTPException(status_code=503,detail=result)
        return result
    return app
app=create_app()
