"""Provider-neutral TTS contract with consent safeguards for voice cloning."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol
SUPPORTED_LANGUAGES={"am","om","ti"}

@dataclass(frozen=True)
class SynthesisRequest:
    text:str
    language:str
    voice_mode:str="generic"
    speaker_reference:str|None=None
    speaker_consent:bool=False

class TTSProvider(Protocol):
    def synthesize(self,request:SynthesisRequest,output_path:str)->dict:...

def validate_request(request:SynthesisRequest)->list[str]:
    errors=[]
    if not request.text.strip():errors.append("text is required")
    if request.language not in SUPPORTED_LANGUAGES:errors.append("language must be am, om or ti")
    if request.voice_mode not in {"generic","cloned"}:errors.append("voice_mode must be generic or cloned")
    if request.voice_mode=="cloned":
        if not request.speaker_reference:errors.append("cloned voice requires a speaker reference")
        if not request.speaker_consent:errors.append("explicit speaker consent is required for voice cloning")
    return errors

class CoquiLocalProvider:
    """Optional local-only adapter; checkpoint and config must already exist on disk."""
    def __init__(self,model_path:str,config_path:str):
        self.model_path=Path(model_path);self.config_path=Path(config_path)
    def synthesize(self,request:SynthesisRequest,output_path:str)->dict:
        errors=validate_request(request)
        if errors:raise ValueError("; ".join(errors))
        if not self.model_path.is_file() or not self.config_path.is_file():
            raise FileNotFoundError("local TTS model and config are required; network downloads are disabled")
        reference=None
        if request.voice_mode=="cloned":
            reference=Path(request.speaker_reference)
            if not reference.is_file():
                raise FileNotFoundError("consented speaker reference audio file was not found")
        try:from TTS.api import TTS
        except ImportError as exc:raise RuntimeError("install the optional Coqui TTS runtime before use") from exc
        engine=TTS(model_path=str(self.model_path),config_path=str(self.config_path),progress_bar=False,gpu=False)
        if reference is not None:
            engine.tts_to_file(text=request.text,speaker_wav=str(reference),
                               language=request.language,file_path=output_path)
        else:
            engine.tts_to_file(text=request.text,language=request.language,file_path=output_path)
        return {"status":"completed","output_path":output_path,"model_source":"local"}
