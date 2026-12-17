"""Speech provider boundary; does not synthesize or transcribe without a configured engine."""
import time
def word_error_rate(reference,hypothesis):
 r=reference.split();h=hypothesis.split()
 if not r:return 0.0 if not h else 1.0
 prev=list(range(len(h)+1))
 for i,word in enumerate(r,1):
  cur=[i]
  for j,token in enumerate(h,1):cur.append(min(cur[-1]+1,prev[j]+1,prev[j-1]+(word!=token)))
  prev=cur
 return prev[-1]/len(r)
def character_error_rate(reference,hypothesis):
 r=list(reference);h=list(hypothesis)
 if not r:return 0.0 if not h else 1.0
 prev=list(range(len(h)+1))
 for i,ch in enumerate(r,1):
  cur=[i]
  for j,t in enumerate(h,1):cur.append(min(cur[-1]+1,prev[j]+1,prev[j-1]+(ch!=t)))
  prev=cur
 return prev[-1]/len(r)
class SpeechPipeline:
 def __init__(self,asr=None,tts=None):self.asr=asr;self.tts=tts
 def readiness(self):
  return {"asr_configured":self.asr is not None,"tts_configured":self.tts is not None,"fallback":"text-only workflow","audio_processed":False}
 def transcribe(self,audio_bytes,language):
  if not self.asr:raise RuntimeError("ASR engine is not configured; no transcript can be generated")
  if not audio_bytes:raise ValueError("audio payload is empty")
  started=time.perf_counter();text=self.asr.transcribe(audio_bytes,language)
  return {"text":text,"language":language,"latency_ms":round((time.perf_counter()-started)*1000,2),"engine":type(self.asr).__name__}
 def synthesize(self,text,language):
  if not self.tts:raise RuntimeError("TTS engine is not configured; no audio can be generated")
  if not text.strip():raise ValueError("text is empty")
  audio=self.tts.synthesize(text,language)
  return {"audio":audio,"language":language,"engine":type(self.tts).__name__}
