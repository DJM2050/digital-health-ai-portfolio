from app.data.fhir_fixtures import PATIENTS, OBSERVATIONS

class FHIRService:
    """Read-only synthetic FHIR R4 fixture service."""
    @staticmethod
    def get_patient(resource_id: str) -> dict | None:
        return next((x for x in PATIENTS if x["id"] == resource_id), None)

    @staticmethod
    def get_observation(resource_id: str) -> dict | None:
        return next((x for x in OBSERVATIONS if x["id"] == resource_id), None)
