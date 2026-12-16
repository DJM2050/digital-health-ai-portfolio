class ECHISAdapter:
    """Integration boundary for an approved eCHIS deployment."""
    def status(self) -> dict:
        return {"adapter":"echis","configured":False,"mode":"stub","write_enabled":False,
                "message":"No eCHIS endpoint or credentials are assumed. Implement against approved national specifications and sandbox."}
