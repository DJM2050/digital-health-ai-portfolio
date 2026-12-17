"""Leakage-aware corpus preparation and optional PEFT training launcher."""
import hashlib,json,re
def normalize(text):
 return " ".join(re.sub(r"\s+"," ",text.strip()).split())
def prepare_corpus(records,minimum_chars=12):
 clean=[];seen=set()
 for r in records:
  text=normalize(r.get("text",""));lang=r.get("language")
  if len(text)<minimum_chars or not lang: continue
  digest=hashlib.sha256((lang+"\0"+text).encode()).hexdigest()
  if digest in seen: continue
  seen.add(digest);clean.append({"text":text,"language":lang,"content_sha256":digest,"source_permission":r.get("source_permission","unknown")})
 if any(x["source_permission"]!="permitted" for x in clean): raise ValueError("all corpus records require explicit permitted source status")
 return clean
def split_by_content_hash(records,holdout_modulus=5):
 if holdout_modulus<2: raise ValueError("holdout_modulus must be at least 2")
 train=[];test=[]
 for r in records:
  bucket=int(r["content_sha256"][:8],16)%holdout_modulus
  (test if bucket==0 else train).append(r)
 if not train or not test: raise ValueError("deterministic split produced an empty partition; add more permitted records")
 return {"train":train,"test":test,"split_method":"content-hash holdout","train_count":len(train),"test_count":len(test)}
def lora_config():
 return {"method":"LoRA","task_type":"SEQ_2_SEQ_LM","r":8,"lora_alpha":16,"lora_dropout":0.05,"target_modules":["q_proj","v_proj"],"training_requires_explicit_model_and_tokenizer":"true","default_model_download":False}
def corpus_manifest(records):
 return {"records":len(records),"languages":sorted({r["language"] for r in records}),"corpus_sha256":hashlib.sha256("".join(sorted(r["content_sha256"] for r in records)).encode()).hexdigest(),"permission_status":"all_permitted"}
