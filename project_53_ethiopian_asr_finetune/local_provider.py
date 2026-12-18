"""Optional Hugging Face CTC inference against an already-downloaded local model."""
from __future__ import annotations
from pathlib import Path

class LocalCTCASR:
    def __init__(self,model_dir:str):
        self.model_dir=Path(model_dir)
        if not self.model_dir.is_dir():raise FileNotFoundError("model_dir must exist locally; remote downloads are disabled")
        self._processor=None;self._model=None

    def load(self):
        try:
            from transformers import AutoModelForCTC,AutoProcessor
        except ImportError as exc:
            raise RuntimeError("install the optional transformers/torch audio runtime") from exc
        self._processor=AutoProcessor.from_pretrained(str(self.model_dir),local_files_only=True)
        self._model=AutoModelForCTC.from_pretrained(str(self.model_dir),local_files_only=True)
        self._model.eval()
        return self

    def transcribe(self,audio_path:str,sample_rate_hz:int=16000)->str:
        if self._processor is None or self._model is None:self.load()
        path=Path(audio_path)
        if not path.is_file():raise FileNotFoundError("audio file not found")
        try:
            import soundfile as sf
            import torch
        except ImportError as exc:
            raise RuntimeError("install soundfile and torch for local ASR inference") from exc
        audio,rate=sf.read(str(path),dtype="float32")
        if rate!=sample_rate_hz:raise ValueError("audio must be resampled to the model sample rate before inference")
        if getattr(audio,"ndim",1)>1:audio=audio.mean(axis=1)
        inputs=self._processor(audio,sampling_rate=rate,return_tensors="pt",padding=True)
        with torch.no_grad():logits=self._model(**inputs).logits
        token_ids=torch.argmax(logits,dim=-1)
        return self._processor.batch_decode(token_ids)[0]
