"""Script-level routing hint only; not language identification."""
def script_profile(text):
 if not text.strip():return {"script":"unknown","language_identified":False,"requires_human_language_selection":True}
 ethiopic=sum(0x1200<=ord(c)<=0x137F for c in text)
 latin=sum(("A"<=c<="Z") or ("a"<=c<="z") for c in text)
 if ethiopic and latin:script="mixed"
 elif ethiopic:script="ethiopic"
 elif latin:script="latin"
 else:script="other"
 return {"script":script,"language_identified":False,"requires_human_language_selection":True,"note":"Script classification cannot distinguish languages that share a script."}
