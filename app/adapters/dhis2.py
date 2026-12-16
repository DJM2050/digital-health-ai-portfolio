from dataclasses import dataclass
from app.config import get_settings

@dataclass
class DHIS2Adapter:
    """Integration boundary. No live writes are implemented in this demo."""
    def status(self) -> dict:
        settings = get_settings()
        configured = bool(settings.dhis2_base_url and settings.dhis2_token)
        return {"adapter":"dhis2","configured":configured,"mode":"stub","write_enabled":False,
                "message":"Configure an approved DHIS2 sandbox and implement authentication, metadata mapping, validation and audit controls before integration."}
