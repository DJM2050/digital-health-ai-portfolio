from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,Field
from .pipeline import SpeechPipeline,word_error_rate,character_error_rate
class TextPair(BaseModel):
 reference:str
 hypothesis:str
def create_app(asr=None,tts=None):
 app=FastAPI(title="Project 28 — Multilingual Speech Pipeline");pipeline=SpeechPipeline(asr,tts)
 @app.get("/health/live")
 def health():return {"status":"ok",**pipeline.readiness(),"supported_language_engines":[]}
 @app.post("/evaluate/transcript")
 def evaluate(req:TextPair):
  return {"wer":word_error_rate(req.reference,req.hypothesis),"cer":character_error_rate(req.reference,req.hypothesis),"evaluation_mode":"reference transcript comparison"}
 return app
app=create_app()
