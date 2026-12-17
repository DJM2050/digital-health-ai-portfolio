"""Optional real PEFT training entry point; dependencies and model are user-supplied."""
def train(dataset_path,model_name_or_path,output_dir):
 try:
  from datasets import load_dataset
  from transformers import AutoTokenizer,AutoModelForSeq2SeqLM,TrainingArguments,Trainer
  from peft import LoraConfig,get_peft_model,TaskType
 except ImportError as e:
  raise RuntimeError("Optional training requires the peft-training extras; CI intentionally does not download models.") from e
 data=load_dataset("json",data_files=dataset_path,split="train")
 tokenizer=AutoTokenizer.from_pretrained(model_name_or_path,local_files_only=True)
 model=AutoModelForSeq2SeqLM.from_pretrained(model_name_or_path,local_files_only=True)
 config=LoraConfig(task_type=TaskType.SEQ_2_SEQ_LM,r=8,lora_alpha=16,lora_dropout=.05,target_modules=["q","v"])
 model=get_peft_model(model,config)
 def encode(batch):
  x=tokenizer(batch["source"],truncation=True,max_length=256)
  y=tokenizer(text_target=batch["target"],truncation=True,max_length=128)
  x["labels"]=y["input_ids"];return x
 tokenized=data.map(encode,batched=True)
 args=TrainingArguments(output_dir=output_dir,per_device_train_batch_size=2,num_train_epochs=1,save_strategy="epoch",report_to=[])
 trainer=Trainer(model=model,args=args,train_dataset=tokenized,tokenizer=tokenizer)
 trainer.train();model.save_pretrained(output_dir);tokenizer.save_pretrained(output_dir)
 return {"output_dir":output_dir,"base_model":model_name_or_path,"training_completed":True}
