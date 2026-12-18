from collections.abc import Callable

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from .normalizer import TerminologyNormalizer
from .project19_adapter import Project19CodeAdapter


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Resolve(Strict):
    surface: str = Field(min_length=1, max_length=512)


class ResolveCode(Strict):
    source_system: str = Field(min_length=1, max_length=256)
    source_code: str = Field(min_length=1, max_length=256)
    source_display: str | None = None


class AddAlias(Strict):
    alias: str = Field(min_length=1, max_length=512)
    concept_id: str = Field(min_length=1, max_length=256)
    display: str = Field(min_length=1, max_length=512)
    reviewer_id: str = Field(min_length=1, max_length=256)
    source_reference: str = Field(min_length=1, max_length=512)
    mapping_version: str = Field(min_length=1, max_length=128)
    approved: bool = False


def create_app(normalizer=None, code_crosswalk=None, reviewer_authorizer: Callable[[str], bool] | None = None):
    app = FastAPI(title="Project 60 — Medical Terminology Normalizer", version="0.2.0")
    app.state.normalizer = normalizer or TerminologyNormalizer()
    app.state.code_crosswalk = code_crosswalk or Project19CodeAdapter()
    # Approval is deny-by-default. Integrators must inject a trusted reviewer
    # authorization function; a caller-supplied reviewer_id is not authentication.
    app.state.reviewer_authorizer = reviewer_authorizer or (lambda reviewer_id: False)

    @app.get("/health/live")
    def health():
        return {"status": "ok", "data_mode": "synthetic-only", "official_terminology": False}

    @app.post("/v1/resolve")
    def resolve(body: Resolve):
        return app.state.normalizer.resolve(body.surface)

    @app.post("/v1/resolve-code")
    def resolve_code(body: ResolveCode):
        return app.state.code_crosswalk.resolve(**body.model_dump())

    @app.post("/v1/aliases", status_code=201)
    def add(body: AddAlias):
        if body.approved and not app.state.reviewer_authorizer(body.reviewer_id):
            raise HTTPException(status_code=403, detail="authorized terminology reviewer approval required")
        return app.state.normalizer.add_reviewed_alias(**body.model_dump())

    return app


app = create_app()
