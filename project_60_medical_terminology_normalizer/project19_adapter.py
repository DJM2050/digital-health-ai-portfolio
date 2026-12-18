"""Reuse Project 19's versioned source-code crosswalk from Project 60."""
from __future__ import annotations
from project_19_terminology.service import TerminologyService

class Project19CodeAdapter:
    """Bridge source-system code resolution to the existing Project 19 registry."""
    def __init__(self,service:TerminologyService|None=None):
        self.service=service or TerminologyService()

    def resolve(self,source_system:str,source_code:str,source_display:str|None=None)->dict:
        return self.service.resolve(source_system,source_code,source_display)
